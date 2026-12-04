# Architecture

DT v1 semantic remote; firmware owns all motor protection, calibration and settings. GUI only in this repository. Manual jog/reset stops on focus loss; presets continue until board stops, STOP, shutdown or communication loss. One outstanding request, 100 ms renewals and firmware 300 ms lease. No automatic reconnect or motion retry. Linux standard-library serial transport and Qt. Firmware codec vendored unchanged from driver branch blob cdba76eb897daa4b56426f3f6e32ea5c94cd175e.
