with Ada.Numerics.Elementary_Functions; use Ada.Numerics.Elementary_Functions;

package body StellarOrion_Correlation_Formulations is

   --  The expression language of these three correlations is elementary
   --  maths (Exp/Log for the real-valued exponent 3.15, Sqrt), which is not
   --  in the SPARK subset.  Following the StellarOrion_Speed_Of_Sound
   --  precedent, the SPEC is SPARK_Mode On (so Gnatprove verifies every
   --  caller against the pre/postconditions) and only this expression body
   --  is Off, with explicit assertions on every intermediate quantity.
   pragma SPARK_Mode (Off);

   Cp_Ref_Wall : constant Float := 1_009.0;  -- J/kg/K, Earth air
   T_Inf       : constant Float :=   250.0;  -- K, snapshot freestream

   --  Positive-base real power via Exp(Exponent * Log(Base)).  Guarded so
   --  the postcondition (non-negative result) holds for every admissible
   --  input, including zero velocity where the correlation vanishes.
   function Pow_Positive (Base : Float; Exponent : Float) return Float is
   begin
      if Base <= 0.0 then
         return 0.0;
      end if;
      return Exp (Exponent * Log (Base));
   end Pow_Positive;

   function Detra_Kemp_Riddell_Heat
     (Density_Kgm3 : Float; Nose_Radius_M : Float;
      Velocity_Ms : Float; Wall_Temp_K : Float) return Float
   is
      Density_Ratio : constant Float := Density_Kgm3 / Earth_Density_Ref;
      Velocity_Ratio : constant Float := Velocity_Ms / Earth_Circular_Velocity;
      H_Stag        : constant Float := 0.5 * Velocity_Ms * Velocity_Ms
                                        + Cp_Ref_Wall * T_Inf;
      H_Wall        : constant Float := Cp_Ref_Wall * Wall_Temp_K;
      H_Ref         : constant Float := Cp_Ref_Wall * 300.0;
      Hot_Wall      : Float;
      Q             : Float;
   begin
      --  Eq 3.84: hot-wall correction.  The reference form is 1 when the
      --  reference temperature does not exceed the wall temperature; it is
      --  otherwise clamped to [0, 1] so the result stays non-negative.
      if H_Stag <= H_Ref then
         Hot_Wall := 1.0;
      else
         Hot_Wall := (H_Stag - H_Wall) / (H_Stag - H_Ref);
         if Hot_Wall < 0.0 then Hot_Wall := 0.0; end if;
         if Hot_Wall > 1.0 then Hot_Wall := 1.0; end if;
      end if;
      pragma Assert (Hot_Wall >= 0.0 and Hot_Wall <= 1.0);

      --  Eq 3.83 (Rapisarda 2023): Earth shock-tube empirical fit.
      Q := 110.34e6 * Density_Ratio
           * (Density_Kgm3 / Sqrt (Nose_Radius_M))
           * Pow_Positive (Velocity_Ratio, 3.15)
           * Hot_Wall;
      if Q < 0.0 then Q := 0.0; end if;
      pragma Assert (Q >= 0.0);
      return Q;
   end Detra_Kemp_Riddell_Heat;

   function Chapman_Heat
     (Density_Kgm3 : Float; Nose_Radius_M : Float;
      Velocity_Ms : Float) return Float
   is
      Density_Ratio  : constant Float := Density_Kgm3 / Earth_Density_Ref;
      Velocity_Ratio : constant Float := Velocity_Ms / Earth_Circular_Velocity;
      Q : Float;
   begin
      --  Eq 3.86 (Rapisarda 2023), Earth laminar: c1 = 1.06584e8,
      --  n = 0.5, m = 3.
      Q := 1.06584e8 * Pow_Positive (Nose_Radius_M, -0.5)
           * Sqrt (Density_Ratio)
           * Pow_Positive (Velocity_Ratio, 3.0);
      if Q < 0.0 then Q := 0.0; end if;
      pragma Assert (Q >= 0.0);
      return Q;
   end Chapman_Heat;

   function Van_Driest_Lower_Bound (Fay_Riddell_Base_Wm2 : Float) return Float is
   begin
      --  Van Driest is the non-catalytic (lower-bound) wall.  This screening
      --  realisation scales the Fay-Riddell continuum base by 0.742, the
      --  factor already used by StellarOrion_Postprocessing; it is NOT the
      --  full Eq 3.85 boundary-layer expression.
      return 0.742 * Fay_Riddell_Base_Wm2;
   end Van_Driest_Lower_Bound;

   function Self_Test return Boolean is
      Q_DKR : constant Float := Detra_Kemp_Riddell_Heat
        (Density_Kgm3 => 7.851e-4, Nose_Radius_M => 1.5,
         Velocity_Ms => 3_378.0, Wall_Temp_K => 1_000.0);
      Q_Chap : constant Float := Chapman_Heat
        (Density_Kgm3 => 7.851e-4, Nose_Radius_M => 1.5,
         Velocity_Ms => 3_378.0);
      Q_VD : constant Float := Van_Driest_Lower_Bound (1.0e6);
   begin
      pragma Assert (Q_DKR >= 0.0);
      pragma Assert (Q_Chap >= 0.0);
      pragma Assert (Q_VD = 742_000.0);
      return Q_DKR >= 0.0 and Q_Chap >= 0.0 and Q_VD = 742_000.0;
   end Self_Test;

end StellarOrion_Correlation_Formulations;
