#detects by given frequency the possibilities for notes,frets,strings played
import numpy as np

note_names=['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
open_string_midi = {1: 64, 2: 59, 3: 55, 4: 50, 5: 45, 6: 40} #dict of open strings numbers and their MIDI
def freq_detector(freq,max_fret=19,max_error=25): #detects the options for a fret number, string number and note name from a given frequency
    matching_strings_frets=[]
    if freq>0:
        midi = 69 + 12 * np.log2(freq / 440.0) #MIDI 69 = A4 = 440Hz; each semitone is a factor of 2^(1/12)
        midi_round=round(midi)
        marginal_error=abs(midi-midi_round)*100
        midi_note_name=note_names[midi_round%12]+str(midi_round//12-1) #a note name in any octave has the same name as in the first octave(which divided to 12)
        if marginal_error>max_error: #more than max_error cents from the nearest note --> treat as noise
            return []
        for open_string,open_midi in open_string_midi.items():
            fret=midi_round-open_midi #fret number
            if 0<=fret<=max_fret: #fret must exist on the guitar (0-19)
                matching_strings_frets.append({"string":open_string,"fret":fret,"note":midi_note_name})

    return matching_strings_frets

