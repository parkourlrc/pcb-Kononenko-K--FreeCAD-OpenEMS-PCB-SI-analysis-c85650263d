#!/usr/bin/env python3
'''
===============================================================================
Filename: plot_excitation.py
-------------------------------------------------------------------------------
Created on: 2025-07-15

License:
    MIT License
    Copyright (c) 2025 Kirill Kononenko
===============================================================================
'''
import numpy as np
import matplotlib.pyplot as plt
import sys

tmax = 1e-8
max_plot_freq = 2e9
t = np.linspace(0, tmax, 1000)  # Time interval from 0 to 1e-8 seconds

# Gaussian excitation parameters
f_c = 1e9  # Frequency in Hz
f_0 = 0.9e9

# Parameters of the unit impulse approximation (Cauchy PDF)
gamma = 1e-11  # scale parameter

# Preparation of the excitation signal
if len(sys.argv) <= 1 or ('--help' in sys.argv) or ('-h' in sys.argv):
    print(
        '''The script takes these command-line arguments: [EXCITATION_WAVEFORM] [PARAMETER_1] ... [PARAMETER_N] [SIGNAL_DURATION] [MAX_PLOT_FREQUENCY],
            where EXCITATION_WAVEFORM is:
                "--gaussian" with parameters: [f_c], [f_0].
            or:
                "--delta" with parameters: [gamma]

            Example usage:
                $ ./plot_excitation.py --gaussian 1e9 0.9e9 1e-8 2e9
                $ ./plot_excitation.py --cauchy 1e-11 1e-8 2e9''')
    sys.exit()
try:
    tmax = float(sys.argv[-2])
    t = np.linspace(0, tmax, 1000)
except Exception as e:
    print(f'error reading signal duration: {e}\r\nUsing default parameters')

try:
    max_plot_freq = float(sys.argv[-1])
except Exception as e:
    print(
        f'error reading maximum plot frequency: {e}\r\nUsing default parameters'
    )

if sys.argv[1] == '--gaussian':
    try:
        f_c = float(sys.argv[2])
        f_0 = float(sys.argv[3])
    except Exception as e:
        print(
            f'error reading signal parameters: {e}\r\nUsing default parameters'
        )
    y = np.cos(2 * np.pi * f_0 * (t - 9 / (2 * np.pi * f_c))) * np.exp(-((
        (2 * np.pi * f_c * t) / 3 - 3)**2))
elif sys.argv[1] == '--cauchy':
    try:
        gamma = float(sys.argv[2])
    except Exception as e:
        print(
            f'error reading signal parameters: {e}\r\nUsing default parameters'
        )
    y = (gamma) * (gamma / (t**2 + gamma**2))

fft_data = np.fft.fft(y, norm='forward')
fft_freq = np.fft.fftfreq(len(fft_data), tmax / len(fft_data))

fig, axs = plt.subplots(2, 1, figsize=(12, 12))

# Plot of the Fourier spectrum
axs[0].plot(fft_freq[:len(fft_freq) // 2],
            np.abs(fft_data)[:len(fft_data) // 2],
            label="Fourier Spectrum Absolute Value",
            color='red')
axs[0].set_xlim([0, max_plot_freq])
axs[0].set_title('Fourier Transform')
axs[0].set_xlabel("Frequency")
axs[0].set_ylabel("Magnitude")
axs[0].grid(True)
axs[0].legend()

# Plot of the excitation signal in the time domain
axs[1].plot(t, y, label='Gaussian Pulse', color='blue')
axs[1].set_title('Excitation Signal')
axs[1].set_xlabel('Time (с)')
axs[1].set_ylabel('Magnitude')
axs[1].grid(True)
axs[1].legend()

plt.tight_layout()
plt.show()
