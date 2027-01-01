# Cyn25

An open firmware for the **Baofeng DM-32UV**, with a spectrum display, a faster scan and new screens.
**It runs only on the DM-32UV. Do not install it on another radio.** Based on [donttellmeimcute's DM32-nxdn-p25](https://github.com/donttellmeimcute/DM32-nxdn-p25), a fork of
[RadioFoundry](https://github.com/RadioFoundry/RadioFoundry).

[Install or update](https://itssviolet.github.io/cyn25/flash/) · [Codeplug editor](https://itssviolet.github.io/cyn25/codeplug/) · [Spectrum guide](guides/spectrum.md) · [Changes](CHANGELOG.md) · [Report a problem](../../issues)

> **Experimental firmware.** You install it at your own risk. Keep a backup of your radio, and transmit only on
> frequencies you are licensed to use.

![The startup screen, and the Cyndrone home screen in the Standard, White/yellow and Light themes](images/cyndrone.png)

## What Cyn25 adds

- **Spectrum.** Bars and a waterfall for the air band, CB, 2 m, marine, 70 cm, LPD433, PMR446, MURS, FRS/GMRS, the
  area around the VFO or your own range. The [Spectrum guide](guides/spectrum.md) explains the screen, the keys and
  the **Peaks:Waterfall** setting.
- **Faster scan.** The VFO scan reads about 100 frequencies a second. Turn the knob to change its direction.
- **The Cyndrone look.** Yellow on black, after *Murder Drones*, with calmer White/yellow, Gray/yellow, Light and High
  contrast themes. Change it in **Settings > Display**.
- **Four home screens.** Cyndrone, Operator, Instrument and Daylight show tones, bandwidth, power, squelch and the MDC1200 IDs
  heard, all at once.
- **Call alert that keeps ringing.** A DMR call alert rings until you answer, dismiss it or 45 seconds pass. There are
  six ringtones and a silent setting.
- **New startup, PROGRAM and About screens.**

![The Operator, Instrument and Daylight home screens](images/home-screens.png)

FM, DMR, P25, NXDN, M17, YSF, D-STAR and the other modes come from the base firmware.
[Its README](https://github.com/donttellmeimcute/DM32-nxdn-p25#readme) explains them.

![The spectrum's band list and sweeps](images/spectrum.png)

## Compared with RadioFoundry

| On the DM-32UV | Cyn25 | RadioFoundry |
|---|---|---|
| Spectrum with bars and waterfall | Yes | No |
| VFO scan at about 100 frequencies a second | Yes | No |
| Cyndrone, Operator, Instrument and Daylight home screens | Yes | No |
| Call alert | Rings until you answer | Rings twice |
| MDC1200 IDs on FM channels | Yes | No |
| M17 and D-STAR | Yes, experimental | No |
| P25 Phase 2 receive | No | Yes |
| Share zones between radios | No | Yes |
| Runs on other radios | No | Yes |

The [full comparison](guides/compare.md) also says which features come from donttellmeimcute's firmware.

## Install or update

You need a Baofeng DM-32UV, its programming cable, and Chrome or Edge on a computer. For a first installation, also keep
the original Baofeng firmware file at hand.

1. Open the [Cyn25 flasher](https://itssviolet.github.io/cyn25/flash/).
2. Choose **Install** if the radio has its original firmware. Choose **Update** if it already runs Cyn25,
   donttellmeimcute or RadioFoundry. An update keeps your channels, settings and calibration.
3. Follow the steps. Keep the backup the page makes, and keep it private: it holds your radio's calibration.
4. Do not unplug the radio until the page says it has finished.

> **Not a Murder Drones fan?** Cyn25 starts with the yellow Cyndrone look. To change it, press **OK** on the radio and
> open **Settings > Display > Visual style**, then pick Operator, Instrument or Daylight. **Theme**, in the same menu,
> only makes the colors calmer.

The flasher always offers the newest version. Older ones are in [Releases](../../releases): to install one, open **Use
my own firmware build** in the flasher and select the `.bin` file.

The firmware does not contain the AMBE codec that DMR voice needs. The flasher takes it from your own radio or from the
Baofeng firmware file you select.

## Codeplug editor

The [codeplug editor](https://itssviolet.github.io/cyn25/codeplug/) edits channels, zones, contacts and the DMR ID
database in the browser. Your codeplug stays on your computer. Choose the ringtone and the Spectrum options on the
radio: the editor does not have them yet.

To use the site and the flasher from your computer, download this repository and run `python3 tools/serve.py`. It opens
them in the browser: use Chrome or Edge.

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

To publish a version, set its number in `core/fork.h` (in the patch) and in `tools/site_config.json`, build it, then run
`python3 tools/add_release.py v2.3.1` and `python3 tools/make_site.py`. The flasher then offers it.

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
