# Cyn25

An open firmware for the **Baofeng DM-32UV**, with a spectrum display, a faster scan and new screens.
Based on [donttellmeimcute's DM32-nxdn-p25](https://github.com/donttellmeimcute/DM32-nxdn-p25), a fork of
[RadioFoundry](https://github.com/RadioFoundry/RadioFoundry).

[Download](../../releases) · [Codeplug editor](https://itssviolet.github.io/cyn25/codeplug/) · [Changes](CHANGELOG.md) · [Report a problem](../../issues)

> **Experimental firmware.** You install it at your own risk. Keep a backup of your radio, and transmit only on
> frequencies you are licensed to use.

![The Operator, Instrument and Daylight home screens](images/home-screens.png)

## What Cyn25 adds

- **Spectrum.** Bars and a waterfall for the air band, CB, 2 m, marine, 70 cm, LPD433, PMR446, MURS, FRS/GMRS, the
  area around the VFO or your own range. Press OK to listen on the cursor's frequency.
- **Faster scan.** The VFO scan reads about 100 frequencies a second. Turn the knob to change its direction.
- **Three home screens.** Operator, Instrument and Daylight show tones, bandwidth, power, squelch and the MDC1200 IDs
  heard, all at once.
- **Call alert that keeps ringing.** A DMR call alert rings until you answer, dismiss it or 45 seconds pass. There are
  six ringtones and a silent setting.
- **New startup, PROGRAM and About screens.**

FM, DMR, P25, NXDN, M17, YSF, D-STAR and the other modes come from the base firmware.
[Its README](https://github.com/donttellmeimcute/DM32-nxdn-p25#readme) explains them.

![The spectrum's band list and sweeps](images/spectrum.png)

## Install

You need a computer with Chrome or Edge, the programming cable, and the Baofeng firmware file or a backup of your radio.

1. Download the `.bin` file from [Releases](../../releases).
2. Open [donttellmeimcute's web flasher](https://donttellmeimcute.github.io/dm32-web-cps-flasher/en/flash/) and choose
   the DM-32UV.
3. For the build, choose **Use my own firmware build** and select the `.bin` file.
4. Follow the steps. Let the flasher make a backup, and keep that file private: it holds your radio's calibration.
5. Do not unplug the radio until the flasher says it has finished.

The `.bin` does not contain the AMBE codec that DMR voice needs. The flasher takes it from your own radio or from the
Baofeng firmware file you select.

## Codeplug editor

The [codeplug editor](https://itssviolet.github.io/cyn25/codeplug/) edits channels, zones, contacts and the DMR ID
database in the browser. Your codeplug stays on your computer. Choose the ringtone and the Spectrum options on the
radio: the editor does not have them yet.

To run it without a connection, download this repository, open a terminal in its folder and run
`python3 -m http.server 8000 --directory docs`. Then open <http://localhost:8000/codeplug/>.

## Build it yourself

On Linux or WSL, with git, make, Python 3 and a C compiler:

```sh
python3 firmware/build.py --source-only       # downloads the base and applies Cyn25's changes
cd firmware/work/base
JOBS=4 SOURCES_ONLY=research/toolchain sh tools/bootstrap_toolchain.sh
sh tools/bootstrap_newlib.sh
cd ../../..
python3 firmware/build.py                     # compiles
```

The toolchain is needed once. All of Cyn25's changes are in [`firmware/cyn25.patch`](firmware/cyn25.patch), on the
base's commit `ddd4f2f6`.

## Support

Cyn25 is free. If you want to help me keep working on it:
[Ko-fi](https://ko-fi.com/its_violet) · [Throne wishlist](https://throne.com/its_violet)

Please also support the people whose work it builds on, listed in [CREDITS.md](CREDITS.md).

## Contact

Discord `its_violet` · [open an issue](../../issues)

## License

The firmware is under [GPL-3.0-or-later](LICENSE). RadioFoundry's files stay MIT, and so does the web site in `docs/`
apart from the files marked otherwise. See [CREDITS.md](CREDITS.md) and [LICENSES](LICENSES).

The name comes from Cyn, a character in *Murder Drones*. This is a fan project, with no connection to Glitch
Productions, Baofeng, RadioFoundry or donttellmeimcute.
