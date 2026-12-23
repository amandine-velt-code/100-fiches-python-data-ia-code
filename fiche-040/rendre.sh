for f in rapport rapport_r; do  # Python, puis R
  quarto render $f.qmd  # toutes équipes
  for e in Plantes Neuro; do  # un par équipe
    quarto render $f.qmd -P equipe:$e -o $f-$e.html
  done
done
quarto render rapport.qmd --to typst  # rapport.pdf
quarto render rapport.qmd --to docx  # Word
