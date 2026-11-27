#this file compares two methods of guitar note detection(FFT with filters, autocorrelation)
#comparison made on 6 recordings(note_recordings directory), one for each open string on the guitar
#final results saved in results directory

import numpy as np
import matplotlib.pyplot as plt
from scipy.io.wavfile import read
from audio_manager import audio_analyzer, detect_frame_freq, autocorrelation
from guitar_note_rec import freq_detector
import os
os.makedirs("results", exist_ok=True)

def get_note(freq): #returns note name if frequency matches real note and ? otherwise
    matches = freq_detector(freq)
    if matches:
        return matches[0]["note"]
    return "?"

def count_correct(results, true_note): #counts the amount of frames where detected note = real note played
    detected = [r for r in results if r[0] > 0]
    correct = 0
    for freq, t, power in detected:
        if get_note(freq) == true_note:
            correct += 1
    return correct, len(detected)

def plot_by_method(ax,name,results,target_freq): #creates a graph of frequency/time each point has attached a frequency and a note name detected(if matched to real note)
    time_vec=[]
    freq_vec=[]
    for freq,t,power in results: #results is list of tuples(freq,time,power)
        if freq>0:
            time_vec.append(t)
            freq_vec.append(freq)
            note=get_note(freq)
            ax.text(t, freq, note, ha="center", va="bottom", fontsize=8) #note name above the point
            ax.text(t, freq, f"{freq:.1f}", ha="center", va="top", fontsize=7) #frequency below the point
    ax.scatter(time_vec,freq_vec)
    ax.axhline(target_freq, color="red", linestyle="--", label=f"true {target_freq} Hz") #target frequency markline
    ax.set_ylim(target_freq - 100, target_freq + 100)
    ax.set_title(name)
    ax.set_xlabel("Time [s]")
    ax.set_ylabel("Frequency [Hz]")
    ax.grid(True)
    ax.legend()

TESTS = [
    ("note_recordings/E1_open.wav", 329.63, "E4"),
    ("note_recordings/B2_open.wav", 246.94, "B3"),
    ("note_recordings/G3_open.wav", 196.00, "G3"),
    ("note_recordings/D4_open.wav", 146.83, "D3"),
    ("note_recordings/A5_open.wav", 110.00, "A2"),
    ("note_recordings/E6_open.wav", 82.41, "E2"),
]

def main():
    for audio_file_names , target_freq,true_note in TESTS:
        fs, audio = read(audio_file_names)
        max_audio=np.max(np.abs(audio))
        if max_audio>0:
            audio = audio / max_audio #normalize amplitude to [-1, 1]

        fft_results = audio_analyzer(audio, fs, method=detect_frame_freq)
        acf_results = audio_analyzer(audio, fs, method=autocorrelation)


        for name, results in [("FFT", fft_results), ("AUTOCORRELATION", acf_results)]:  #for each method and audio prints expected note and the amount of correct note detections/frames
            correct, total = count_correct(results, true_note)
            print(f"{name} expected {true_note} correct {correct}/{total}")

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6)) #creates two subplots of ACF and FFT by their detected frequencies through time and the note name
        plot_by_method(ax1,"FFT",fft_results,target_freq)
        plot_by_method(ax2,"ACF",acf_results,target_freq)
        plt.savefig(f"results/compare_{target_freq}Hz.png")
        plt.close()

if __name__ == "__main__":
    main()