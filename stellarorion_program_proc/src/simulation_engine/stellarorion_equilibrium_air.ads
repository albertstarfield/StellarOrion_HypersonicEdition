--  StellarOrion_Equilibrium_Air  (spec, SPARK_Mode On)
--  Equilibrium composition of five-species air (N2, O2, NO, N, O) for the
--  analytic screening path.  This is a SELF-CONTAINED, verifiable capability
--  unit: it is deliberately NOT wired into the Fay--Riddell heat flux,
--  because for the Le = 1 form used by StellarOrion (Rapisarda 2023 Eq 3.82)
--  the dissociation-enthalpy term h_D is excluded; adding equilibrium
--  chemical enthalpy or equilibrium mixture mass to that flux degrades
--  agreement with the flight-reconstruction reference.  See THERMO_PROVENANCE.md.
--
--  The thermochemical model is the NASA seven-coefficient polynomial form
--  (NASA SP-273, McBride & Gordon 1971) with GRI-Mech 3.0 coefficient sets
--  (released 1999-07-30).  Equilibrium is solved by three dissociation /
--  exchange reactions: N2 <-> 2N, O2 <-> 2O, N2 + O2 <-> 2NO, using a
--  bounded, damped fixed-point iteration on the reaction extents.
--
--  SPARK_Mode is On in the spec so GNATprove checks every caller against the
--  contracts.  The body is SPARK_Mode Off (Exp/Log and self-test I/O are
--  non-SPARK runtime calls), following the stellarorion_speed_of_sound and
--  stellarorion_correlation_formulations precedent.
package StellarOrion_Equilibrium_Air is
   pragma SPARK_Mode (On);

   --  Molar mass of the equilibrium mixture [g/mol].  Valid roughly 14..29.
   function Equilibrium_Molar_Mass
     (Temperature_K : Float; Pressure_Atm : Float) return Float
   with
     Pre  => Temperature_K >= 200.0 and Temperature_K <= 6_000.0
             and Pressure_Atm > 0.0 and Pressure_Atm <= 100.0,
     Post => Equilibrium_Molar_Mass'Result >= 14.0
             and Equilibrium_Molar_Mass'Result <= 29.0;

   --  Mass-specificmixture enthalpy [J/kg], referenced consistently to
   --  ~298 K; valid roughly 0 .. 3.0e7 J/kg over the Pre range.
   function Equilibrium_Enthalpy_Jkg
     (Temperature_K : Float; Pressure_Atm : Float) return Float
   with
     Pre  => Temperature_K >= 200.0 and Temperature_K <= 6_000.0
             and Pressure_Atm > 0.0 and Pressure_Atm <= 100.0,
     Post => Equilibrium_Enthalpy_Jkg'Result >= 0.0
             and Equilibrium_Enthalpy_Jkg'Result <= 3.0e7;

   --  Simple executable self-test: returns True when the solver produces
   --  physically sensible mole fractions and a positive enthalpy at a few
   --  reference (T, p) points.  No rendering / thesis dependency.
   function Self_Test return Boolean
   with Pre => True, Post => True;

end StellarOrion_Equilibrium_Air;
