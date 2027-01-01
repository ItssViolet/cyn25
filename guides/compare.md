# Cyn25 and RadioFoundry

Cyn25 is made only for the Baofeng DM-32UV. RadioFoundry also runs on other radios. This page compares the two on the
DM-32UV.

Much of what RadioFoundry does not have comes from
[donttellmeimcute's firmware](https://github.com/donttellmeimcute/DM32-nxdn-p25), which Cyn25 is based on. The
**From** column says whose work it is.

## Only in Cyn25

| Feature | Cyn25 | RadioFoundry | From |
|---|---|---|---|
| [Spectrum](spectrum.md) with bars and waterfall | Yes | No | Cyn25 |
| VFO scan at about 100 frequencies a second | Yes | No | Cyn25 |
| Change the scan's direction with the knob | Yes | No | Cyn25 |
| Cyndrone, Operator, Instrument and Daylight home screens | Yes | No | Cyn25 |
| DMR call alert | Rings until you answer, up to 45 s, with six ringtones | Rings twice | Cyn25 |
| MDC1200 IDs on FM channels | Yes | No | donttellmeimcute |
| M17 and D-STAR | Yes, experimental | No | donttellmeimcute |
| AES-256 on P25 and NXDN | Yes, experimental | No | donttellmeimcute |
| Frequency Scan tool | Yes | No | donttellmeimcute |
| AIS ship receiver | Yes | No | donttellmeimcute |
| Signal level graph | Yes | No | donttellmeimcute |

## Only in RadioFoundry

| Feature | Cyn25 | RadioFoundry |
|---|---|---|
| Radios | Baofeng DM-32UV only | DM-32UV and other models |
| P25 Phase 2 receive | No | Yes |
| Share zones between radios over DMR | No | Yes |
| Single frequency repeater | No | Yes |
| Status page, rigctl, APRS-IS and SNMP over the programming cable | No | Yes |
| Choose the features of your own build in the browser | No | Yes |

## In both

- FM with CTCSS and DCS, air band and broadcast FM reception
- DMR voice, text messages, roaming and Tier III trunking
- AES-256 on DMR
- P25 Phase 1, conventional and trunked
- NXDN and YSF
- APRS, GPS and satellite passes
- Hotspot, dual watch, zone scan and VFO

Compared on 29 December 2026: Cyn25 v2.3.1 and RadioFoundry's standard DM-32UV build at commit `fa29b51`. The list comes
from the source code and manuals, not from tests on the air. RadioFoundry changes often, so check
[its page](https://github.com/RadioFoundry/RadioFoundry) for news.
