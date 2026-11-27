#this file contains FFT detection method, autocorrelation detection method and audio_analyzer
#audio_analyzer(cuts signal into frames,sends frames to methods)
import numpy as np
from scipy.signal import  find_peaks



def detect_frame_freq(frame,fs,silence_th=0.01,th_ratio=0.3): #detects the most likely to be frequency of a note played on the guitar using FFT with a 70-1200Hz frequency limit
    RMS=np.sqrt(np.mean(frame**2)) #signal loudness (root mean square)
    if RMS<silence_th: #Low RMS = silenced signal
        return 0.0,0
    hanning_signal=np.hanning(len(frame)) #hanning window smoothes the frame edges
    smooth_signal=hanning_signal*frame
    Rfft_signal=np.fft.rfft(smooth_signal,n=fs) #fft on signal
    powers_of_signal=np.abs(Rfft_signal)**2
    freqs_of_signal=np.fft.rfftfreq(fs,d=1/fs) #frequencies list of the fft
    powers_of_signal[freqs_of_signal<70]=0 #70Hz < guitar frequencies < 1200 Hz
    powers_of_signal[freqs_of_signal>1200]=0
    total_max_power=np.max(powers_of_signal)
    peaks_over_th=find_peaks(powers_of_signal,height=total_max_power*th_ratio)[0] #finds the local maximum (points suspected of being fundamental frequencies)
    if len(peaks_over_th)==0:
        return 0.0,0
    lowest_idx=peaks_over_th[0]#lowest peak above threshold = likely fundamental
    fundamental_freq=freqs_of_signal[lowest_idx]
    return float(fundamental_freq),powers_of_signal[lowest_idx]




def autocorrelation(frame,fs,fmin=70,fmax=1200,silence_th=0.01): #detects the most likely to be frequency of a note played on the guitar using ACF
    frame=frame-np.mean(frame) #remove DC offset
    RMS=np.sqrt(np.mean(frame**2))
    if RMS<silence_th:
        return 0.0,0.0
    frame_len=len(frame)
    fft_frq=np.fft.rfft(frame * np.hanning(frame_len), n=2*frame_len) #zero-pad to 2x length to avoid circular wrap-around
    autocorr = np.fft.irfft(fft_frq * np.conj(fft_frq))[:frame_len] #autocorrelation computed via FFT
    autocorr /=autocorr[0] + 1e-10 #normalizes all values according to signal with 0. thus 0 offset=1
    max_shift_sample=min(int(fs/fmin),frame_len-1)
    min_shift_sample=int(fs/fmax)
    if max_shift_sample<=min_shift_sample:
        return 0.0,0.0
    autocorr_guitar=autocorr[min_shift_sample:max_shift_sample] #correlation segment of guitar frequencies
    peak_corr_idx=np.argmax(autocorr_guitar)+min_shift_sample #best correlation index
    correlation=autocorr[peak_corr_idx] #best correlation value
    if correlation<0.5: #weak periodicity -> treat as no pitch
        return 0.0,0.0
    A,B,C=autocorr[peak_corr_idx-1],autocorr[peak_corr_idx],autocorr[peak_corr_idx+1] # sub-sample peak refinement (parabola through 3 points)
    denominator=A-2*B+C
    if denominator==0:
        parabolic_shift=0
    else:
        parabolic_shift=0.5*(A-C)/denominator
    parabolic_idx=parabolic_shift+peak_corr_idx
    return fs/parabolic_idx,float(correlation)




def audio_analyzer(full_signal,fs,window_sec=0.25,interval_sec=0.1,method=detect_frame_freq):  #divides the full audio into frames. each frame sent to a detection method. returns list of tuples (detected frequency,time,power of signal)
    frame_discr_size=int(window_sec*fs)
    interval_discr_size=int(interval_sec*fs)
    audio_frq_detect_list=[]
    for str_sample in range(0,int(len(full_signal)-frame_discr_size+1),interval_discr_size):
        frame=full_signal[str_sample:str_sample+frame_discr_size]
        frqs,powers=method(frame,fs)
        audio_frq_detect_list.append((frqs,str_sample/fs,powers))
    return audio_frq_detect_list



