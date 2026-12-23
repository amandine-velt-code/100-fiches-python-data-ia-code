d <- read.csv("visites.csv")
v <- aggregate(conv ~ id + variante + canal,
               data = d, FUN = max)  # visiteurs
# logistique à canal égal ; IC de Wald
m <- glm(conv ~ variante + canal, binomial, v)
round(exp(cbind(OR = coef(m),
                confint.default(m)))[-1, ], 2)
