SELECT lmfdb_label, lmfdb_iso, conductor, "absD", jinv, ainvs, rank, analytic_rank
FROM ec_curvedata
WHERE conductor BETWEEN %s AND %s
ORDER BY conductor, lmfdb_label;
