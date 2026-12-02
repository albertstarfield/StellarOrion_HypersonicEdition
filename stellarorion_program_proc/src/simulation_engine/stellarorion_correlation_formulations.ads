package StellarOrion_Correlation_Formulations is
   pragma SPARK_Mode (On);

   --  SPARK contracts for the three analytic heat-flux formulations added to
   --  the selectable pipeline alongside Fay-Riddell and Sutton-Graves.  These
   --  are SCREENING correlations (Rapisarda 2023, Eqs 3.83-3.86), not a DSMC
   --  substitute.  The spec is SPARK_Mode On so GNATprove checks every caller
   --  against the contracts; see the body for the documented extern boundary.

   Earth_Density_Ref : constant Float := 1.225;      -- kg/m^3
   Earth_Circular_Velocity : constant Float := 7_905.4;  -- m/s

   function Detra_Kemp_Riddell_Heat
     (Density_Kgm3  : Float;
      Nose_Radius_M : Float;
      Velocity_Ms   : Float;
      Wall_Temp_K   : Float)
      return Float
   with
     Pre  => Density_Kgm3 >= 0.0
             and Nose_Radius_M > 0.0
             and Velocity_Ms >= 0.0
             and Wall_Temp_K >= 0.0
             and Wall_Temp_K <= 6_000.0,
     Post => Detra_Kemp_Riddell_Heat'Result >= 0.0;
   --  Rapisarda (2023) Eq 3.83-3.84, Earth air, super-catalytic cold-wall
   --  shock-tube fit with a hot-wall enthalpy correction.

   function Chapman_Heat
     (Density_Kgm3  : Float;
      Nose_Radius_M : Float;
      Velocity_Ms   : Float)
      return Float
   with
     Pre  => Density_Kgm3 >= 0.0
             and Nose_Radius_M > 0.0
             and Velocity_Ms >= 0.0,
     Post => Chapman_Heat'Result >= 0.0;
   --  Rapisarda (2023) Eq 3.86 with Earth laminar constants
   --  c1 = 1.06584e8, n = 0.5, m = 3.

   function Van_Driest_Lower_Bound (Fay_Riddell_Base_Wm2 : Float) return Float
   with
     Pre  => Fay_Riddell_Base_Wm2 >= 0.0,
     Post => Van_Driest_Lower_Bound'Result >= 0.0
             and Van_Driest_Lower_Bound'Result <= Fay_Riddell_Base_Wm2;
   --  Non-catalytic wall LOWER bound.  Rapisarda Eq 3.85 needs stagnation
   --  density, stagnation viscosity and velocity gradient; here the validated
   --  Fay-Riddell result is scaled by the documented 0.742 non-catalytic
   --  factor used in stellarorion_postprocessing.Compute_VD_Heat_Flux.  This
   --  is a screening scaling, not a full implementation of Eq 3.85.

   function Self_Test return Boolean
   with Pre => True, Post => True;
   --  Assertions on the formulation contracts; returns True when all pass.

end StellarOrion_Correlation_Formulations;
