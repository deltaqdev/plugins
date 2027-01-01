# Summaries for a small experiment.
library(stats)

threshold <- 0.05
groups <- c("control", "treated")

summarize_group <- function(values, trim = 0.1) {
  list(
    mean = mean(values, trim = trim),
    n = length(values)
  )
}

report <- function(data) {
  for (group in groups) {
    values <- data[data$group == group, "score"]
    if (length(values) == 0L) {
      next
    }
    result <- summarize_group(values)
    cat(sprintf("%s: %.2f\n", group, result$mean))
  }
  invisible(TRUE)
}

data <- data.frame(group = rep(groups, 5), score = rnorm(10))
report(data)
