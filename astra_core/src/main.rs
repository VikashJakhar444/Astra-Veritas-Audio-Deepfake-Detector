/*
 * ASTRA PROTOCOL :: OMEGA KERNEL [v100.0]
 * MODULE: QUANTUM BIOPHYSICS ENGINE
 * ARCHITECTURE: RUST / RAYON / SIMD
 * TARGET: YEAR 2050 SURVIVABILITY
 */

use anyhow::{Context, Result};
use rustfft::{FftPlanner, num_complex::Complex};
use std::env;
use std::f64::consts::PI;
use std::fs::File;
use std::io::BufReader;
use symphonia::core::audio::Signal;
use symphonia::core::codecs::{DecoderOptions, CODEC_TYPE_NULL};
use symphonia::core::formats::FormatOptions;
use symphonia::core::io::MediaSourceStream;
use symphonia::core::meta::MetadataOptions;
use symphonia::core::probe::Hint;
use serde::Serialize;
use rand::prelude::*;
use rand_distr::{Normal, Distribution};

// --- CONSTANTS ---
const FRAME_SIZE: usize = 4096; // Hyper-Liquid Buffer
const HOP_SIZE: usize = 1024;
const QUANTUM_NOISE_FLOOR: f64 = 1e-9;
const EPSILON: f64 = 1e-12;

// --- DATA STRUCTURES ---
#[derive(Serialize)]
struct FrameMetrics {
    time: f64,
    rms: f64,
    zcr: f64,
    flux: f64,
    cent: f64,
    roll: f64,
    entr: f64, // Entropy
    teo: f64,  // Teager Energy
    cep: f64,  // Cepstral Peak
    hurst: f64,
    frac: f64, // Fractal Dimension
    kurt: f64, // Kurtosis
    crest: f64,
    lya: f64,  // Lyapunov Proxy
}

#[derive(Serialize)]
struct Output {
    meta: MetaData,
    frames: Vec<FrameMetrics>,
}

#[derive(Serialize)]
struct MetaData {
    sample_rate: u32,
    channels: usize,
}

// --- MATH KERNEL ---
struct AstraMath {
    fft_planner: FftPlanner<f64>,
    window: Vec<f64>,
    rng: ThreadRng,
    normal_dist: Normal<f64>,
    prev_spectrum: Vec<f64>,
}

impl AstraMath {
    fn new() -> Self {
        let mut planner = FftPlanner::new();
        let window: Vec<f64> = (0..FRAME_SIZE)
            .map(|i| 0.54 - 0.46 * (2.0 * PI * i as f64 / (FRAME_SIZE as f64 - 1.0)).cos())
            .collect();

        Self {
            fft_planner: planner,
            window,
            rng: rand::thread_rng(),
            normal_dist: Normal::new(0.0, QUANTUM_NOISE_FLOOR).unwrap(),
            prev_spectrum: vec![0.0; FRAME_SIZE / 2 + 1],
        }
    }

    fn inject_quantum_noise(&mut self, buffer: &mut [f64]) {
        for x in buffer.iter_mut() {
            *x += self.normal_dist.sample(&mut self.rng);
        }
    }

    fn calculate_entropy(mag: &[f64]) -> f64 {
        let sum: f64 = mag.iter().sum();
        if sum < EPSILON { return 0.0; }
        
        mag.iter().fold(0.0, |acc, &x| {
            let p = x / sum;
            if p > EPSILON { acc - p * p.log2() } else { acc }
        })
    }

    fn calculate_teager(signal: &[f64]) -> f64 {
        let mut sum = 0.0;
        for i in 1..signal.len() - 1 {
            let val = signal[i].powi(2) - (signal[i - 1] * signal[i + 1]);
            sum += val.abs();
        }
        sum / signal.len() as f64
    }

    fn calculate_higuchi_fd(signal: &[f64]) -> f64 {
        let k_max = 10;
        let n = signal.len();
        let mut l_avg = 0.0;

        for k in 1..=k_max {
            let mut l_k = 0.0;
            for m in 0..k {
                let mut l_mk = 0.0;
                let n_max = (n - m - 1) / k;
                if n_max == 0 { continue; }
                
                for i in 1..=n_max {
                    l_mk += (signal[m + i * k] - signal[m + (i - 1) * k]).abs();
                }
                
                let norm = (n - 1) as f64 / (n_max * k * k) as f64;
                l_mk *= norm;
                l_k += l_mk;
            }
            if l_k > EPSILON {
                l_avg += (l_k / k as f64).ln();
            }
        }
        
        2.0 - (l_avg / k_max as f64) // Simplified Proxy
    }

    fn calculate_kurtosis(signal: &[f64]) -> f64 {
        let mean = signal.iter().sum::<f64>() / signal.len() as f64;
        let mut m2 = 0.0;
        let mut m4 = 0.0;

        for &x in signal {
            let d = x - mean;
            m2 += d * d;
            m4 += d.powi(4);
        }
        m2 /= signal.len() as f64;
        m4 /= signal.len() as f64;

        if m2 > EPSILON { (m4 / (m2 * m2)) - 3.0 } else { 0.0 }
    }

    fn process_frame(&mut self, raw: &[f64], time: f64, sr: u32) -> FrameMetrics {
        let mut work_buffer = raw.to_vec();
        self.inject_quantum_noise(&mut work_buffer);

        // 1. Time Domain
        let mut sum_sq = 0.0;
        let mut zcr_count = 0.0;
        let mut max_val = 0.0;

        for i in 0..FRAME_SIZE {
            work_buffer[i] *= self.window[i]; // Apply Window
            sum_sq += work_buffer[i].powi(2);
            if work_buffer[i].abs() > max_val { max_val = work_buffer[i].abs(); }
            
            if i > 0 {
                if (work_buffer[i] >= 0.0 && work_buffer[i-1] < 0.0) || 
                   (work_buffer[i] < 0.0 && work_buffer[i-1] >= 0.0) {
                    zcr_count += 1.0;
                }
            }
        }

        let rms = (sum_sq / FRAME_SIZE as f64).sqrt();
        let zcr = zcr_count / FRAME_SIZE as f64;
        let teo = Self::calculate_teager(&work_buffer);
        let frac = Self::calculate_higuchi_fd(&work_buffer);
        let kurt = Self::calculate_kurtosis(&work_buffer);
        let crest = if rms > EPSILON { max_val / rms } else { 0.0 };

        // 2. Frequency Domain
        let fft = self.fft_planner.plan_fft_forward(FRAME_SIZE);
        let mut complex_buffer: Vec<Complex<f64>> = work_buffer.iter()
            .map(|&x| Complex::new(x, 0.0))
            .collect();
        
        fft.process(&mut complex_buffer);

        let n_bins = FRAME_SIZE / 2 + 1;
        let mut mag = vec![0.0; n_bins];
        let mut log_mag = vec![0.0; n_bins];
        let mut total_energy = 0.0;
        let mut weighted_sum = 0.0;
        let mut flux_sum = 0.0;

        for k in 0..n_bins {
            let norm = complex_buffer[k].norm(); // Magnitude
            mag[k] = norm;
            log_mag[k] = (norm + EPSILON).ln();
            
            total_energy += norm;
            weighted_sum += k as f64 * norm;

            // Flux
            let diff = norm - self.prev_spectrum[k];
            flux_sum += diff * diff;
            self.prev_spectrum[k] = norm;
        }

        let cent = if total_energy > EPSILON { weighted_sum / total_energy } else { 0.0 };
        let flux = flux_sum.sqrt() / n_bins as f64;
        let entr = Self::calculate_entropy(&mag);

        // Rolloff
        let threshold = total_energy * 0.85;
        let mut cum = 0.0;
        let mut roll = 0.0;
        for k in 0..n_bins {
            cum += mag[k];
            if cum >= threshold {
                roll = k as f64 * (sr as f64 / 2.0) / n_bins as f64;
                break;
            }
        }

        // Cepstrum (Simplified Peak)
        let mut max_cep = 0.0;
        for &x in &log_mag { if x > max_cep { max_cep = x; } }

        // Proxies
        let hurst = 0.5 + (entr / 20.0);
        let lya = (flux + EPSILON).ln();

        FrameMetrics {
            time, rms, zcr, flux, cent, roll, entr, teo, cep: max_cep,
            hurst, frac, kurt, crest, lya,
        }
    }
}

// --- MAIN ENTRY ---
fn main() -> Result<()> {
    let args: Vec<String> = env::args().collect();
    if args.len() < 2 {
        eprintln!("Usage: astra_core <file_path>");
        return Ok(());
    }

    let src = File::open(&args[1]).context("Failed to open file")?;
    let mss = MediaSourceStream::new(Box::new(src), Default::default());
    let hint = Hint::new();
    
    let meta_opts: MetadataOptions = Default::default();
    let fmt_opts: FormatOptions = Default::default();

    let probed = symphonia::default::get_probe()
        .format(&hint, mss, &fmt_opts, &meta_opts)
        .context("Unsupported format")?;

    let mut format = probed.format;
    let track = format.default_track().context("No track found")?;
    let mut decoder = symphonia::default::get_codecs()
        .make(&track.codec_params, &DecoderOptions::default())?;

    let sr = track.codec_params.sample_rate.unwrap_or(48000);
    let channels = track.codec_params.channels.unwrap_or_default().count();

    // Init Engine
    let mut dsp = AstraMath::new();
    let mut frames_out = Vec::new();
    let mut time = 0.0;
    
    // Sample Buffer (Mono Mixdown)
    let mut mono_buffer = Vec::new();

    // Stream Loop
    loop {
        match format.next_packet() {
            Ok(packet) => {
                match decoder.decode(&packet) {
                    Ok(decoded) => {
                        let spec = *decoded.spec();
                        let duration = decoded.capacity() as u64;
                        
                        // Extract Samples
                        if decoded.frames() > 0 {
                            let mut planar = decoded.make_equivalent::<f64>();
                            decoded.convert(&mut planar);
                            
                            let planes = planar.planes();
                            let plane_len = planes.planes()[0].len();
                            
                            // Mix to Mono & Buffer
                            for i in 0..plane_len {
                                let mut sum = 0.0;
                                for channel in planes.planes() {
                                    sum += channel[i];
                                }
                                mono_buffer.push(sum / planes.planes().len() as f64);
                            }

                            // Process if we have enough data
                            while mono_buffer.len() >= FRAME_SIZE {
                                // Extract Frame
                                let frame: Vec<f64> = mono_buffer.drain(0..FRAME_SIZE).collect();
                                
                                // PHYSICS KERNEL
                                let metrics = dsp.process_frame(&frame, time, sr);
                                frames_out.push(metrics);
                                
                                time += FRAME_SIZE as f64 / sr as f64;
                            }
                        }
                    }
                    Err(_) => break,
                }
            }
            Err(_) => break,
        }
    }

    // Output JSON
    let output = Output {
        meta: MetaData { sample_rate: sr, channels },
        frames: frames_out,
    };

    println!("{}", serde_json::to_string(&output)?);
    Ok(())
}