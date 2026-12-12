# Signed WGCNA with objective soft-threshold selection.
# Required packages: WGCNA, dynamicTreeCut
# Input: results/expression_log.csv (samples x genes), already filtered for low expression.
options(stringsAsFactors = FALSE)
library(WGCNA)
allowWGCNAThreads()

expr <- read.csv("results/expression_log.csv", row.names = 1, check.names = FALSE)
datExpr <- as.data.frame(t(expr))

# Objective power: smallest power with scale-free fit >= 0.90 (signed hybrid network).
powers <- c(1:20)
sft <- pickSoftThreshold(datExpr, powerVector = powers, networkType = "signed hybrid",
                         corFnc = "bicor", corOptions = list(use = "p", maxPOutliers = 0.1))
fit <- sft$fitIndices
softPower <- min(fit$Power[fit$SFT.R.sq >= 0.90], na.rm = TRUE)
write.csv(data.frame(selected_power = softPower, fit), "results/wgcna_soft_threshold.csv", row.names = FALSE)

# Biweight midcorrelation adjacency -> TOM; block size 20000.
adjacency <- adjacency(datExpr, power = softPower, type = "signed hybrid", corFnc = "bicor",
                       corOptions = list(use = "p", maxPOutliers = 0.1))
TOM <- TOMsimilarity(adjacency, TOMType = "signed")
dissTOM <- 1 - TOM

geneTree <- hclust(as.dist(dissTOM), method = "average")
dynamicMods <- cutreeDynamic(dendro = geneTree, distM = dissTOM, deepSplit = 2,
                             pamRespectsDendro = FALSE, minClusterSize = 30)
dynamicColors <- labels2colors(dynamicMods)

# Merge highly similar modules (mergeCutHeight = 0.25).
MEList <- moduleEigengenes(datExpr, colors = dynamicColors)
MEs <- MEList$eigengenes
merge <- mergeCloseModules(datExpr, dynamicColors, cutHeight = 0.25, verbose = 3)
moduleColors <- merge$colors
MEs <- merge$newMEs

traits <- read.csv("results/traits.csv", row.names = 1)
moduleTraitCor <- bicor(MEs, traits, use = "p", maxPOutliers = 0.1)
moduleTraitPvalue <- corPvalueStudent(moduleTraitCor, nrow(datExpr))
write.csv(moduleTraitCor, "results/wgcna_module_trait_cor.csv")
write.csv(moduleTraitPvalue, "results/wgcna_module_trait_p.csv")
write.csv(data.frame(gene = colnames(datExpr), module = moduleColors),
          "results/wgcna_gene_module.csv", row.names = FALSE)
