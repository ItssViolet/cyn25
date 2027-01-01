# Spectrum

The Spectrum shows which frequencies of a band are in use. It steps through the band, measures the signal on each
frequency and draws the levels. PTT does nothing while it is open.

## Open it

1. Press **OK**, then **Tools**, then **Spectrum**. In the VFO you can also open it from **Signal tools** on the Quick screen.
2. Pick a band and press **OK**. **Around VFO** covers 1 MHz on each side of the VFO frequency.
3. For your own range, type **Start** and **End** in MHz, then press **OK** on **Start sweep**.

CB needs **Tools > RX past bands** turned on.

## Read the screen

![The Spectrum while it sweeps, and while you listen](../images/spectrum-40.png)

- **Bars, at the top:** the signal on each frequency now. A taller bar is a stronger signal. The small marks above the
  bars are the recent peaks. The dimmer bars along the bottom are noise.
- **Waterfall, at the bottom:** the same band over time. Each line is one sweep, and the newest is at the top. In the
  Cyndrone look, violet is weak and yellow and white are strong. In the others, blue is weak and red is strong. A vertical stripe is a signal that stays on, and a short piece is a brief transmission.
- **Vertical line:** the cursor. The large number is its frequency, and its level is below in dBm. A number closer to zero
  is a stronger signal.

## Keys

| Key | While it sweeps | While you listen |
|---|---|---|
| Knob, Up, Down | Move the cursor | Tune |
| P1, P2 | Narrower or wider part of the band | Narrower or wider filter. In the air band, the 8.33 or 25 kHz step |
| OK | Listen on the cursor's frequency | Sweep again |
| # | Go to the next signal | Listen to the next signal |
| * | Clear the peaks and the waterfall | The same |
| Hold OK | Open the VFO on this frequency | The same |
| Back | Leave | Leave |

Turn the knob faster, or hold Up or Down, to move faster.

## Peaks:Waterfall

This setting divides the screen between the bars and the waterfall. The first number is the share for the bars (the
peaks), and the second is the share for the waterfall. It changes only the picture, not the reception.

1. In the band list, go down to **Peaks:Waterfall** and press **OK**. The value changes color.
2. Change it with the knob or Up and Down, from 20:80 to 80:20, and press **OK**.

![The setting, then the screen at 20:80, 40:60 and 80:20](../images/spectrum-ratio.png)

| Value | Use it to |
|---|---|
| 20:80 | See who transmitted during the last sweeps: small bars, long waterfall |
| 40:60 | See both. This is the value the radio starts with |
| 80:20 | Compare signal levels: tall bars, short waterfall |

## After signal

This says what happens when a signal you are listening to ends. **Stay** keeps listening on that frequency. **Resume**
goes back to the sweep after 2, 5 or 10 seconds.

## What it can miss

The radio has one receiver and measures about 100 frequencies a second. PMR446 takes about a third of a second and the
air band about 8 seconds. A short transmission on a wide band can start and end between two sweeps, so use a narrower
range to catch it.
