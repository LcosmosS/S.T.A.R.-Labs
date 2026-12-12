using Hecke

# Hecke is resolved from the exact source commit in the workflow before this job.
const REQUIRED_HECKE_VERSION = v"0.41.4"
const INPUT_PATH = get(ENV, "ACSC_INPUT_CSV", "independent-inputs.csv")
const OUTPUT_PATH = get(ENV, "ACSC_HECKE_CSV", "hecke-local-results.csv")

function parse_rational(s::AbstractString)
    value = strip(s)
    if occursin("/", value)
        parts = split(value, "/")
        length(parts) == 2 || error("invalid rational: $value")
        return QQ(parse(BigInt, parts[1])) / QQ(parse(BigInt, parts[2]))
    end
    return QQ(parse(BigInt, value))
end

function normalise_reduction_type(value)
    value == EllipticCurveReduction.good && return "good"
    value == EllipticCurveReduction.split_multiplicative && return "split_multiplicative"
    value == EllipticCurveReduction.nonsplit_multiplicative && return "nonsplit_multiplicative"
    value == EllipticCurveReduction.additive && return "additive"
    error("unsupported Hecke reduction enum: $(repr(value))")
end

function valuation_integer(n, p::Int)
    # Hecke/Nemo returns ZZRingElem for rational numerators and denominators;
    # normalize through its exact decimal representation rather than requiring
    # the value to subtype Julia's built-in Integer.
    x = abs(parse(BigInt, string(n)))
    x == 0 && return typemax(Int)
    v = 0
    while x % p == 0
        x ÷= p
        v += 1
    end
    return v
end

function valuation_q(x, p::Int)
    numerator_value = numerator(x)
    denominator_value = denominator(x)
    return valuation_integer(numerator_value, p) - valuation_integer(denominator_value, p)
end

function csv_cell(value)
    s = string(value)
    safe_prefix = lstrip(s)
    if !isempty(safe_prefix) && first(safe_prefix) in ('=', '+', '-', '@')
        s = "'" * s
    end
    s = replace(s, "\\" => "\\\\", "\"" => "\"\"")
    return "\"" * s * "\""
end

function csv_fields(line::AbstractString)
    # Builder emits canonical simple CSV with no quoted commas in any field.
    return split(chomp(line), ",")
end

function main()
    if Base.pkgversion(Hecke) != REQUIRED_HECKE_VERSION
        error("Hecke version mismatch: got $(Base.pkgversion(Hecke)); required $REQUIRED_HECKE_VERSION")
    end

    lines = readlines(INPUT_PATH)
    isempty(lines) && error("empty frozen input matrix")
    length(lines) - 1 == 1560 || error("expected 1,560 frozen input rows; found $(length(lines)-1)")
    header = csv_fields(lines[1])
    index = Dict(name => i for (i, name) in enumerate(header))
    required = ["model_index", "label", "representative_id", "p",
                "a1", "a2", "a3", "a4", "a6",
                "expected_conductor_exponent", "expected_minimal_discriminant_valuation"]
    all(haskey(index, name) for name in required) || error("missing required input columns")

    open(OUTPUT_PATH, "w") do io
        println(io, "model_index,label,representative_id,p,status,kodaira_symbol,reduction_class,conductor_exponent,minimal_discriminant_valuation,tamagawa_number,tame_epsilon_p,wild_swan_exponent_candidate,independent_tame_conductor_exponent,conductor_derivation,expected_conductor_exponent,expected_minimal_discriminant_valuation,minimal_model_diagnostic,error")
        for line in lines[2:end]
            isempty(strip(line)) && continue
            row = csv_fields(line)
            length(row) == length(header) || error("input CSV row has wrong field count")
            getv(k) = row[index[k]]
            model = getv("model_index")
            label = getv("label")
            representative = getv("representative_id")
            p = parse(Int, getv("p"))
            expected_f = getv("expected_conductor_exponent")
            expected_v = getv("expected_minimal_discriminant_valuation")
            try
                ainvs = [parse_rational(getv("a1")), parse_rational(getv("a2")),
                         parse_rational(getv("a3")), parse_rational(getv("a4")),
                         parse_rational(getv("a6"))]
                E = elliptic_curve(ainvs)
                ld = tates_algorithm_local(E, p, EllipticCurveLocalData)
                kodaira = string(ld.kodaira_symbol)
                reduction = normalise_reduction_type(ld.reduction_type)
                conductor_value = Int(ld.conductor_valuation)
                vdelta_value = Int(ld.discriminant_valuation)
                cp = string(Int(ld.tamagawa_number))
                model_ainvs = a_invariants(ld.minimal_model)
                a1, a2, a3, a4, a6 = model_ainvs
                b2 = a1^2 + 4*a2; b4 = a1*a3 + 2*a4; b6 = a3^2 + 4*a6
                c4 = b2^2 - 24*b4
                c6 = -b2^3 + 36*b2*b4 - 216*b6
                vc4 = valuation_q(c4, p); vc6 = valuation_q(c6, p)
                vd = valuation_q(discriminant(ld.minimal_model), p)
                vd == vdelta_value || error("Hecke minimal-model discriminant valuation mismatch")
                epsilon = reduction == "good" ? 0 : (occursin("multiplicative", reduction) ? 1 : 2)
                delta_candidate = conductor_value - epsilon
                delta_candidate >= 0 || error("negative Swan exponent candidate")
                independent_tame = missing
                if p >= 5
                    (vc4 >= 4 && vc6 >= 6 && vd >= 12) && error("p>=5 minimality criterion detects non-minimal model")
                    independent_tame = vd == 0 ? 0 : (vc4 == 0 ? 1 : 2)
                    independent_tame == conductor_value || error("p>=5 independent tame conductor formula disagrees")
                    delta_candidate == 0 || error("p>=5 wild exponent must vanish")
                end
                status = (string(conductor_value) == expected_f && string(vdelta_value) == expected_v) ? "OK" : "MISMATCH"
                diagnostic = replace(join(string.(model_ainvs), "|"), "," => ";")
                independent_tame_output = ismissing(independent_tame) ? "" : string(independent_tame)
                derivation = p >= 5 ? "p_gt_3_minimal_invariant_criterion" :
                    "tate_branch_wild_candidate_pending_independent_swan_or_functional_equation"
                values = (model, label, representative, p, status, kodaira, reduction,
                          conductor_value, vdelta_value, cp, epsilon, delta_candidate,
                          independent_tame_output, derivation, expected_f, expected_v, diagnostic, "")
                println(io, join(csv_cell.(values), ","))
            catch err
                message = replace(sprint(showerror, err), "\n" => " ")
                values = (model, label, representative, p, "ERROR", "", "", "", "", "", "", "", "", "", expected_f, expected_v, "", message)
                println(io, join(csv_cell.(values), ","))
            end
        end
    end
    println("Hecke adapter completed for $(length(lines)-1) frozen input rows.")
end

main()
