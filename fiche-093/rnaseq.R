# BiocManager::install(c("DESeq2", "edgeR"))
library(DESeq2); library(edgeR)
lire <- function(f) read.csv(f, row.names = 1)
comptes <- as.matrix(lire("comptages.csv"))
ech <- lire("echantillons_rnaseq.csv")
ech[] <- lapply(ech, factor)  # traite : 0 = témoin
stopifnot(colnames(comptes) == rownames(ech))
modele <- ~ lot + traite  # DESeq2 et edgeR

# 1. DESeq2 : tailles, dispersions rétrécies, Wald
dds <- DESeqDataSetFromMatrix(comptes, ech, modele)
dds <- dds[rowSums(counts(dds) >= 10) >= 4, ]
dds <- DESeq(dds, quiet = TRUE)
res <- results(dds, alpha = 0.05)  # défaut 0,1

# 2. Même test, dispersions gène par gène
dds_gene <- dds
dispersions(dds_gene) <- mcols(dds)$dispGeneEst
dds_gene <- nbinomWaldTest(dds_gene, quiet = TRUE)
res_gene <- results(dds_gene, alpha = 0.05)

# 3. edgeR : filtre, TMM, quasi-dispersion, test F
dge <- DGEList(comptes, group = ech$traite)
dge <- dge[filterByExpr(dge), ,
           keep.lib.sizes = FALSE]
dge <- normLibSizes(dge)
plan <- model.matrix(modele, ech)
ajust <- glmQLFit(dge, plan)
test_f <- glmQLFTest(ajust, coef = "traite1")
res_edger <- topTags(test_f, n = Inf)$table

# 4. Bilan face à la vérité (simulée)
verite <- lire("verite.csv")
bilan <- function(gene, padj) {
  ok <- !is.na(padj) & padj < 0.05
  vrai <- verite[gene, "log2fc_vrai"] != 0
  c(retenus = sum(ok), vrais = sum(ok & vrai),
    faux = sum(ok & !vrai))
}
rbind("par gène" = bilan(rownames(res_gene),
                         res_gene$padj),
      DESeq2 = bilan(rownames(res), res$padj),
      edgeR = bilan(rownames(res_edger),
                    res_edger$FDR))
