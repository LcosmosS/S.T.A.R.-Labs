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
        return parse(BigInt, parts[1]) // parse(BigInt, parts[2])
    end
    return parse(BigInt, value) // BigInt(1)
end

function normalise_reduction_type(value)
    s = lowercase(string(value))
    if occursin("good", s)
        return "good"
    elseif occursin("split", s) && occursin("multip", s)
        return "split_multiplicative"
    elseif occursin("nonsplit", s) && occursin("multip", s)
        return "nonsplit_multiplicative"
    elseif occursin("multip", s)
        error("Hecke returned an ambiguous multiplicative reduction type: $s")
    end
    return "additive"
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
    header = csv_fields(lines[1])
    index = Dict(name => i for (i, name) in enumerate(header))
    required = ["model_index", "label", "representative_id", "p",
                "a1", "a2", "a3", "a4", "a6",
                "expected_conductor_exponent", "expected_minimal_discriminant_valuation"]
    all(haskey(index, name) for name in required) || error("missing required input columns")

    open(OUTPUT_PATH, "w") do io
        println(io, "model_index,label,representative_id,p,status,kodaira_symbol,reduction_class,conductor_exponent,minimal_discriminant_valuation,tamagawa_number,expected_conductor_exponent,expected_minimal_discriminant_valuation,minimal_model_diagnostic,error")
        for line in lines[2:end]
            isempty(strip(line)) && continue
            row = csv_fields(line)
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
                conductor = string(Int(ld.conductor_valuation))
                vdelta = string(Int(ld.discriminant_valuation))
                cp = string(Int(ld.tamagawa_number))
                status = (conductor == expected_f && vdelta == expected_v) ? "OK" : "MISMATCH"
                diagnostic = replace(string(ld.minimal_model), "," => ";")
                println(io, join((model, label, representative, p, status, kodaira,
                                  reduction, conductor, vdelta, cp, expected_f, expected_v,
                                  diagnostic, ""), ","))
            catch err
                message = replace(sprint(showerror, err), "," => ";", "\n" => " ")
                println(io, join((model, label, representative, p, "ERROR", "", "", "", "",
                                  "", expected_f, expected_v, "", message), ","))
            end
        end
    end
    println("Hecke adapter completed for $(length(lines)-1) frozen input rows.")
end

main()
