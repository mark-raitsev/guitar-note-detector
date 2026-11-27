# Guitar Note Detector

Compares two frequency detection methods (FFT and autocorrelation) on recordings
of the six open guitar strings, and maps the detected frequency to a note, string and fret.

This is a redesigned project(the original project was made in high school via Matlab, and focused mainly about FFT)

![comparison](results/compare_110.0Hz.png)

## How it works
1. The recording is cut into 0.25s frames (every 0.1s).
2. Each frame goes through one of two methods:
   - FFT: lowest strong peak in the 70-1200Hz spectrum (chosen because overtones are often stronger than the fundamental).
   - Autocorrelation: finds the waveform which corresponds best to periodic shift of the signal and takes its frequency.
3. The frequency is converted to a MIDI note number, then to note name, string and fret.

## Results
| Expected note | FFT [Correct detection/Frames] | ACF [Correct detection/Frames] |
|:-------------:|:------------------------------:|:------------------------------:|
|E4|              0/45              |              9/45              |
|B3|              0/25              |              4/25              |
|G3|              7/35              |              7/31              |
|D3|              1/15              |              2/14              |
|A2|              0/24              |             16/22              |
|E2|              0/15              |              4/11              |


## What I found
The project started as FFT method only. As seen in the results, FFT fails to detect the correct note on most strings.
A possible explanation (not verified by measurement): the guitar body acts like a resonant system, analogous to a series RLC circuit. 
The mass of the top plate and of the air in the soundhole acts as an inductor (L), the air trapped in the body acts as a capacitor (C), and losses, including radiated sound, act as a resistor (R).
Below the resonance (around 100-200Hz) this system responds weakly, like a high-pass filter, so the fundamental of the low strings is radiated less than its overtones. As a result, the fundamental can be weaker than its overtones in the spectrum, and FFT peak picking may miss it.
To overcome this problem we apply the autocorrelation method. This method shifts the signal and checks for the best correlation between the original signal and the shifted one. The frequency is then fs divided by the shift (in samples) with the best correlation. 
This method works better as seen in the results due to it searching for correlation rather than just signal power. Autocorrelation isn't perfect either: some frames are detected an octave off, and frames at the start of a pluck or during decay can give random frequencies.

## Run
```bash
pip install -r requirements.txt
python compare.py    # run from the project folder
python recorder.py   # record your own sample
```

## Limitations and future work
- Only open strings, one note at a time.
- Sensitive to recording quality and background noise.
- Future: pick the first strong autocorrelation peak to reduce octave errors.
- Future: hardware (FPGA/Verilog) implementation of the autocorrelation.

## Notes
File names are `<note><string number>_open` (E1 = string 1, E6 = string 6).
I used Claude to learn about autocorrelation and to review my code.