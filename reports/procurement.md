# Procurement research (2025-12-15)

BOMs: `reports/bom_rigA.csv` (89.9 EUR chosen), `reports/bom_rigB.csv` (130.0 EUR chosen). Soft caps 150 and 450 EUR.
Prices are indicative, from search results or typical retail (idealo, Kiwi Electronics, Thomann, AliExpress); recheck at purchase.

## Chosen approach: calibrate, do not buy accuracy

- Pressure: MPXV7002DP (about 12 EUR) + home-made water manometer (about 3 EUR). 1 Pa = 0.102 mm water; 500 mm U-tube covers the 2500 Pa range. Fit a correction curve; recheck monthly.
- Temperature/humidity: SHT45 (11.99 EUR at Kiwi Electronics, +-0.1 C, +-1 %RH), two units (room + plenum).
- Frequency: no calibration needed; the interface crystal is about 0.09 cents. Electret capsules suffice; mic response affects only peak shape, not resonance frequency.
- Motion: the owner's Prusa MK3 is the stage (nozzle carrier on the toolhead, tube cradle on the bed); only stage-2 if the stage-1 check passes.
- Audio: Behringer UMC202HD (59.90 EUR on idealo) or any 2-in/2-out interface the owner already owns.
- Rejected: Sensirion SDP810-500Pa (range only 500 Pa), TE MS5525 module (55 USD), SDP/ABP parts unless the cheap sensor fails calibration, DS18B20 (+-0.5 C).

## Open confirmations for the owner

- Which items are already owned: audio interface, MCU board (ESP32/Pico), speakers, tape, 3 m hose/boxes.
- Approve the purchase list (about 220 EUR total, 14 EUR Rig A if the interface and speaker are owned).
