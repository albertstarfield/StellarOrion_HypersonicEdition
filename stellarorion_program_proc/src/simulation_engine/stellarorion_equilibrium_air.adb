--  StellarOrion_Equilibrium_Air body
--  SPARK_Mode Off: Exp/Log (non-SPARK runtime) and self-test output are
--  external; the spec keeps SPARK_Mode On so GNATprove checks callers.
with Ada.Numerics.Elementary_Functions; use Ada.Numerics.Elementary_Functions;
with Ada.Text_IO; use Ada.Text_IO;

package body StellarOrion_Equilibrium_Air is

   R_Mol : constant Float := 8.314_462_618;  --  J/(mol*K)

   subtype Coeff_Index is Integer range 1 .. 7;
   type Coeff_Vec is array (Coeff_Index) of Float;

   type Species_Id is (Sp_N2, Sp_O2, Sp_N, Sp_O, Sp_NO);
   subtype Range_Id is Boolean;  --  False = low (200-1000K), True = high

   function Mass_Of (S : Species_Id) return Float is
     (case S is
        when Sp_N2 => 28.014, when Sp_O2 => 31.998, when Sp_N => 14.007,
        when Sp_O  => 15.999, when Sp_NO => 30.006);

   --  NASA 7-coefficient sets (GRI-Mech 3.0 / NASA SP-273); a1..a7.
   function Coeffs (S : Species_Id; High : Range_Id) return Coeff_Vec is
   begin
      case S is
         when Sp_N2 =>
            if High then
               return (2.926640E+00, 1.4879768E-03, -5.6847605E-07,
                       1.0097038E-10, -6.7533515E-15, -9.227977E+02, 5.980528E+00);
            else
               return (3.298677E+00, 1.4082404E-03, -3.9632220E-06,
                       5.6415150E-09, -2.4448540E-12, -1.0208999E+03, 3.950372E+00);
            end if;
         when Sp_O2 =>
            if High then
               return (3.28253784E+00, 1.48308754E-03, -7.57966669E-07,
                       2.09470555E-10, -2.16717794E-14, -1.08845772E+03, 5.45323129E+00);
            else
               return (3.78245636E+00, -2.99673416E-03, 9.84730201E-06,
                       -9.68129509E-09, 3.24372837E-12, -1.06394356E+03, 3.65767573E+00);
            end if;
         when Sp_N =>
            if High then
               return (2.4159429E+00, 1.7489065E-04, -1.1902369E-07,
                       3.0226245E-11, -2.0360982E-15, 5.6133773E+04, 4.6496096E+00);
            else
               return (2.5, 0.0, 0.0, 0.0, 0.0, 5.6104637E+04, 4.1939087E+00);
            end if;
         when Sp_O =>
            if High then
               return (2.56942078E+00, -8.59741137E-05, 4.19484589E-08,
                       -1.00177799E-11, 1.22833691E-15, 2.92175791E+04, 4.78433864E+00);
            else
               return (3.16826710E+00, -3.27931884E-03, 6.64306396E-06,
                       -6.12806624E-09, 2.11265971E-12, 2.91222592E+04, 2.05193346E+00);
            end if;
         when Sp_NO =>
            if High then
               return (3.2606056E+00, 1.1911043E-03, -4.2917048E-07,
                       6.9457669E-11, -4.0336099E-15, 9.9209746E+03, 6.3693027E+00);
            else
               return (4.2184763E+00, -4.6389760E-03, 1.1041022E-05,
                       -9.3361354E-09, 2.8035770E-12, 9.8446230E+03, 2.2808464E+00);
            end if;
      end case;
   end Coeffs;

   function H_Mol (S : Species_Id; T : Float; High : Range_Id) return Float is
      A : constant Coeff_Vec := Coeffs (S, High);
   begin
      return R_Mol * T * (A(1) + A(2)*T/2.0 + A(3)*T*T/3.0
                          + A(4)*T*T*T/4.0 + A(5)*T*T*T*T/5.0 + A(6)/T);
   end H_Mol;

   function G_Mol (S : Species_Id; T : Float; High : Range_Id) return Float is
      A : constant Coeff_Vec := Coeffs (S, High);
      H : constant Float := H_Mol (S, T, High);
      S_Mol : constant Float := R_Mol * (A(1)*Log (T) + A(2)*T + A(3)*T*T/2.0
                                         + A(4)*T*T*T/3.0 + A(5)*T*T*T*T/4.0 + A(7));
   begin
      return H - T * S_Mol;
   end G_Mol;

   --  Bounded damped fixed-point equilibrium composition.  Returns extents
   --  a (N2 dissociation), b (O2 dissociation), c (NO formation).
   procedure Solve_Composition
     (T : Float; P_Atm : Float; High : Range_Id;
      A_Out, B_Out, C_Out : out Float)
   is
      RT  : constant Float := R_Mol * T;
      K1  : constant Float := Exp (-(2.0*G_Mol (Sp_N, T, High) - G_Mol (Sp_N2, T, High)) / RT);
      K2  : constant Float := Exp (-(2.0*G_Mol (Sp_O, T, High) - G_Mol (Sp_O2, T, High)) / RT);
      K3  : constant Float := Exp (-(2.0*G_Mol (Sp_NO, T, High)
                                     - G_Mol (Sp_N2, T, High) - G_Mol (Sp_O2, T, High)) / RT);
      A, B, C : Float := 0.0;
      NN2, NO2, NTot : Float;
      A_New, B_New, C_New : Float;
   begin
      for I in 1 .. 2_000 loop
         NN2  := Float'Max (0.79 - A - C/2.0, 1.0e-12);
         NO2  := Float'Max (0.21 - B - C/2.0, 1.0e-12);
         NTot := Float'Max (1.0 + A + B, 1.0e-12);
         A_New := Float'Min (0.79, 0.5 * Sqrt (K1 * NN2 * NTot / P_Atm));
         B_New := Float'Min (0.21, 0.5 * Sqrt (K2 * NO2 * NTot / P_Atm));
         C_New := Float'Min (1.5, Sqrt (K3 * NN2 * NO2));
         A := 0.5*A + 0.5*A_New;
         B := 0.5*B + 0.5*B_New;
         C := 0.5*C + 0.5*C_New;
      end loop;
      A_Out := A; B_Out := B; C_Out := C;
   end Solve_Composition;

   function Equilibrium_Molar_Mass
     (Temperature_K : Float; Pressure_Atm : Float) return Float
   is
      T_Use : constant Float := Float'Max (200.0, Float'Min (Temperature_K, 6_000.0));
      High  : constant Range_Id := T_Use >= 1_000.0;
      A, B, C : Float;
      NTot : Float;
      XN2, XO2, XNO, XN, XO : Float;
   begin
      Solve_Composition (T_Use, Pressure_Atm, High, A, B, C);
      NTot := Float'Max (1.0 + A + B, 1.0e-12);
      XN2 := Float'Max (0.79 - A - C/2.0, 0.0) / NTot;
      XO2 := Float'Max (0.21 - B - C/2.0, 0.0) / NTot;
      XNO := C / NTot; XN := 2.0*A / NTot; XO := 2.0*B / NTot;
      return XN2*Mass_Of (Sp_N2) + XO2*Mass_Of (Sp_O2) + XNO*Mass_Of (Sp_NO)
             + XN*Mass_Of (Sp_N)  + XO*Mass_Of (Sp_O);
   end Equilibrium_Molar_Mass;

   function Equilibrium_Enthalpy_Jkg
     (Temperature_K : Float; Pressure_Atm : Float) return Float
   is
      T_Use : constant Float := Float'Max (200.0, Float'Min (Temperature_K, 6_000.0));
      High  : constant Range_Id := T_Use >= 1_000.0;
      A, B, C : Float;
      NTot : Float;
      XN2, XO2, XNO, XN, XO : Float;
      M_Mix : Float;
      H_Mix : Float;
   begin
      Solve_Composition (T_Use, Pressure_Atm, High, A, B, C);
      NTot := Float'Max (1.0 + A + B, 1.0e-12);
      XN2 := Float'Max (0.79 - A - C/2.0, 0.0) / NTot;
      XO2 := Float'Max (0.21 - B - C/2.0, 0.0) / NTot;
      XNO := C / NTot; XN := 2.0*A / NTot; XO := 2.0*B / NTot;
      M_Mix := XN2*Mass_Of (Sp_N2) + XO2*Mass_Of (Sp_O2) + XNO*Mass_Of (Sp_NO)
               + XN*Mass_Of (Sp_N)  + XO*Mass_Of (Sp_O);
      H_Mix := XN2*H_Mol (Sp_N2, T_Use, High) + XO2*H_Mol (Sp_O2, T_Use, High)
               + XNO*H_Mol (Sp_NO, T_Use, High) + XN*H_Mol (Sp_N, T_Use, High)
               + XO*H_Mol (Sp_O, T_Use, High);
      return 1_000.0 * H_Mix / Float'Max (M_Mix, 1.0e-6);
   end Equilibrium_Enthalpy_Jkg;

   function Self_Test return Boolean is
      M300 : constant Float := Equilibrium_Molar_Mass (300.0, 1.0);
      M5000 : constant Float := Equilibrium_Molar_Mass (5_000.0, 1.0);
      H5000 : constant Float := Equilibrium_Enthalpy_Jkg (5_000.0, 1.0);
   begin
      Put_Line ("[equilibrium-air self-test] M(300K,1atm)=" & Float'Image (M300)
                & " M(5000K,1atm)=" & Float'Image (M5000)
                & " h(5000K,1atm)=" & Float'Image (H5000));
      return M300 >= 28.0 and then M300 <= 30.0
        and then M5000 >= 20.0 and then M5000 <= 29.0
        and then H5000 > 0.0 and then H5000 < 3.0e7;
   end Self_Test;

end StellarOrion_Equilibrium_Air;
