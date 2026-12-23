# Données du schéma de la fiche 93 (non imprimé) : relance
# rnaseq.R puis écrit la VST de DESeq2 (pour l'ACP) et les
# résultats de results() (pour le volcano plot).
suppressPackageStartupMessages(source("rnaseq.R"))
# vst() exige au moins nsub = 1000 gènes ; ici 869 :
# on applique directement la transformation.
vsd <- varianceStabilizingTransformation(dds)
write.csv(round(assay(vsd), 4), "schema_vst.csv")
write.csv(data.frame(gene = rownames(res),
                     log2fc = round(res$log2FoldChange, 4),
                     padj = signif(res$padj, 4)),
          "schema_volcano.csv", row.names = FALSE)
