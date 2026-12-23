stopifnot(
  nrow(df) == 120,                 # 120 souris
  all(df$poids > 0, na.rm = TRUE)  # poids > 0
)
