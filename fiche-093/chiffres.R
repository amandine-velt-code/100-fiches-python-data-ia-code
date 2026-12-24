# Vérifie les chiffres de la fiche 93 tirés de DESeq2 et
# edgeR (non imprimé). Relance rnaseq.R.
suppressPackageStartupMessages(source("rnaseq.R"))
vr <- function(g) verite[g, "log2fc_vrai"] != 0
# gènes gardés et vrais effets parmi eux
stopifnot(nrow(dds) == 869, sum(vr(rownames(dds))) == 84,
          nrow(dge) == 881, sum(vr(rownames(dge))) == 87)
# dispersions par gène au plancher (1e-8) : 108
stopifnot(sum(mcols(dds)$dispGeneEst < 1e-6) == 108)
# padj NA (filtrage indépendant) : 17
stopifnot(sum(is.na(res$padj)) == 17)
# faux positifs de DESeq2 : 3 sur 5 ont |log2FC| > 1 ;
# ce filtre après coup perd 9 des 62 vrais positifs
ok <- which(res$padj < 0.05)
fp <- ok[!vr(rownames(res)[ok])]
tp <- ok[vr(rownames(res)[ok])]
stopifnot(length(fp) == 5, length(tp) == 62,
          sum(abs(res$log2FoldChange[fp]) > 1) == 3,
          sum(abs(res$log2FoldChange[tp]) <= 1) == 9)
# taux de faux positifs : 7 %, 3 %, 30 %
stopifnot(round(100 * 5 / 67) == 7, round(100 * 2 / 58) == 3,
          round(100 * 27 / 89) == 30)
# par gène : alpha sous-estimé pour 26 des 27 faux positifs
o1 <- which(res_gene$padj < 0.05)
f1 <- o1[!vr(rownames(res_gene)[o1])]
stopifnot(length(f1) == 27,
          sum(mcols(dds_gene)$dispGeneEst[f1] <
                verite[rownames(res_gene)[f1], "alpha_vrai"]) == 26)
# tester le seuil 0,5 : DESeq2 36 gènes, edgeR 41, aucun faux
rt <- results(dds, alpha = 0.05, lfcThreshold = 0.5)
ok <- which(rt$padj < 0.05)
stopifnot(length(ok) == 36, all(vr(rownames(rt)[ok])))
tr <- glmTreat(ajust, coef = "traite1", lfc = 0.5)
t2 <- topTags(tr, n = Inf)$table
ok <- rownames(t2)[t2$FDR < 0.05]
stopifnot(length(ok) == 41, all(vr(ok)))
# facteurs de taille : ceux du code Python
sf <- c(1.383, 0.6982, 1.446, 1.184, 1.145, 0.7176,
        0.6374, 1.28)
stopifnot(all(abs(sizeFactors(dds) - sf) < 1e-3))
cat("chiffres R du texte : conformes\n")
