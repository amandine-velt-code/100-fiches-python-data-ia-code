# BiocManager::install(c("DESeq2", "edgeR"))
library(DESeq2); library(edgeR)
lire <- function(f) read.csv(f, row.names = 1)
k <- as.matrix(lire("comptages.csv"))
ech <- lire("echantillons_rnaseq.csv")
ech[] <- lapply(ech, factor)  # traite : 0 = témoin
stopifnot(colnames(k) == rownames(ech))  # ordre
modele <- ~ lot + traite  # DESeq2 et edgeR
# DESeq() : tailles, dispersions rétrécies, Wald
dds <- DESeqDataSetFromMatrix(k, ech, modele)
dds <- dds[rowSums(counts(dds) >= 10) >= 4, ]
dds <- DESeq(dds, quiet = TRUE)
res <- results(dds, alpha = 0.05)  # défaut 0,1
d1 <- dds  # même test, dispersions par gène
dispersions(d1) <- mcols(d1)$dispGeneEst
d1 <- nbinomWaldTest(d1, quiet = TRUE)
r1 <- results(d1, alpha = 0.05)
# edgeR : filtre, TMM, quasi-dispersion, test F
y <- DGEList(k, group = ech$traite)
y <- y[filterByExpr(y), , keep.lib.sizes = FALSE]
y <- normLibSizes(y)
X <- model.matrix(modele, ech)
q <- glmQLFTest(glmQLFit(y, X), coef = "traite1")
tt <- topTags(q, n = Inf)$table
v <- lire("verite.csv")  # vérité (simulée)
bilan <- function(gene, padj) {
  ok <- !is.na(padj) & padj < 0.05
  vrai <- v[gene, "log2fc_vrai"] != 0
  c(retenus = sum(ok), vrais = sum(ok & vrai),
    faux = sum(ok & !vrai))
}
rbind("par gène" = bilan(rownames(r1), r1$padj),
      DESeq2 = bilan(rownames(res), res$padj),
      edgeR = bilan(rownames(tt), tt$FDR))
