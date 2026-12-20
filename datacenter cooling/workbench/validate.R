a <- read.csv("out/benchmark.csv")
j <- rep(40,16)
b <- 35
x <- 30
err <- numeric(nrow(a))
for(i in seq_len(nrow(a))){
  err[i] <- max(abs(c(j,b,x)-as.numeric(a[i,c(paste0("T",0:15),"b","x")])))
  q <- a$g[i]*(j-b)/16
  h <- a$flow[i]*2150*(b-x)
  j <- j+(as.numeric(a[i,paste0("W",0:15)])-q)/1125
  x <- x+(h-6500*(x-a$ambient[i]))/85000
  b <- b+(sum(q)-h-14.3*(b-a$ambient[i]))/(810*.65*2150)
}
stopifnot(max(err)<1e-8)
write.csv(data.frame(samples=nrow(a),max_error_C=max(err)),"out/R_validation.csv",row.names=FALSE)
s <- read.csv("out/scenarios.csv")
pdf("out/comparison.pdf",width=11,height=7)
for (fluid in unique(s$fluid)){
  z <- s[s$fluid==fluid,]
  par(mfrow=c(2,1),mar=c(5,4,3,1))
  colors <- c("#277DA1","#F8961E","#43AA8B")
  for (v in c("maxJ","it")){
    m <- t(matrix(z[[v]],ncol=3))
    barplot(m,beside=TRUE,col=colors,names.arg=unique(z$fault),las=2,
      ylab=if(v=="it") "IT energy (kWh)" else "Peak junction (deg C)",
      main=paste(fluid," / 30 minute simulation"),ylim=c(0,max(m)*1.22))
    legend("top",legend=unique(z$control),fill=colors,horiz=TRUE,bty="n")
  }
}
dev.off()
print(max(err))
