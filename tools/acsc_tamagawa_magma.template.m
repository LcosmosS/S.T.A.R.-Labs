// Magma batch adapter for ACSC-TAMAGAWA-001.
// The Python runner replaces @@CASES@@ and @@OUTPUT@@ with frozen, exact inputs.
// A licensed Magma executable is required; this file is not a substitute for Magma.
Q := Rationals();
ACSC_TAMAGAWA_CASES := @@CASES@@;
ACSC_TAMAGAWA_OUTPUT := @@OUTPUT@@;

out := Open(ACSC_TAMAGAWA_OUTPUT, "w");
for c in ACSC_TAMAGAWA_CASES do
    model_index := c[1];
    label := c[2];
    representative_id := c[3];
    ainvs := c[4];
    bad_primes := c[5];
    E := EllipticCurve(ainvs);
    for p in bad_primes do
        info, local_minimal_model := LocalInformation(E, p);
        reduction_type := ReductionType(E, p);
        // TSV columns: model index, p, v_p(minimal discriminant), f_p,
        // Tamagawa number, Kodaira symbol, reduction class, split flag,
        // and local minimal model provenance.
        fprintf out, "%o\t%o\t%o\t%o\t%o\t%o\t%o\t%o\t%o\n",
            model_index, p, info[2], info[3], info[4],
            Sprint(info[5]), reduction_type, Sprint(info[6]),
            Sprint(local_minimal_model);
        Flush(out);
    end for;
end for;
delete out;
