# NASA 7-coefficient thermodynamic fit — provenance

## Source
- File: `thermo30_GRI_Mech3.txt` (222 lines), copied verbatim from the
  GRI-Mech 3.0 thermodynamics data file.
- Upstream: http://combustion.berkeley.edu/gri-mech/version30/files30/thermo30.dat
- GRI-Mech Version 3.0 Thermodynamics, released 1999-07-30, NASA Polynomial
  format for CHEMKIN-II (Smith, Golden, Frenklach, et al., GRI-Mech 3.0).
- Polynomial form originates from NASA SP-273 (McBride & Gordon).

## What was extracted
The five species of the codebase `Five_Species` air model
(`stellarorion_types.ads`: N2, O2, NO, N, O) NASA 7-coefficients, each with a
high-temperature set (1000-3500/5000 K) and a low-temperature set (200-1000 K):

    cp/R = a1 + a2*T + a3*T^2 + a4*T^3 + a5*T^4
    h/(R*T) = a1 + a2*T/2 + a3*T^2/3 + a4*T^3/4 + a5*T^4/5 + a6/T

Coefficients were parsed programmatically with the regex
`[-+]?\d\.\d+E[-+]\d+` (14 numbers per species: high a1..a7 then low a1..a7).
Manual/fixed-width transcription was found unreliable (adjacent negative
numbers are concatenated without spaces) and was discarded.

## Fidelity caveats (honest)
- Composition is FROZEN air (mole fractions X_N2=0.7884, X_O2=0.2116, others
  zero). Dissociation is NOT modeled, so at high stagnation temperature this
  fit under-predicts the chemical (dissociation) enthalpy and therefore the
  Fay-Riddell heat flux. It is more faithful than the previous constant-Cp
  clamp but is NOT full equilibrium real-gas chemistry.
- Polynomial validity ends near 5000 K (N2 high-T range); above that the
  fitted polynomials extrapolate unphysically (cp becomes negative past
  ~6500 K). The stagnation property temperature is therefore capped at
  5000 K, documented in code.
- NASA enthalpies are referenced to ~298 K. Enthalpy is applied consistently
  to BOTH stagnation and wall states so the reference offset cancels in the
  (h_s - h_w) term of the Fay-Riddell expression.

## Validation (Python, frozen-air mixture, mass-averaged)
cp: 1009.9 J/kg/K @300 K, 1150.9 @1000 K, 1260.4 @2000 K, 1318.9 @3500 K,
1302.3 @5000 K. Fay-Riddell flux (cap 5000 K): IRVE-3 screen Rn=1.5 m
13.24 W/cm^2 (literature 13.83), GA design Rn=1.1 m 15.46 W/cm^2,
high-Mach point 10.73 W/cm^2 (below literature — frozen composition).
