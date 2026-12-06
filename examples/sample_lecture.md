# Backpropagation and Gradient Descent
Gradient descent updates model parameters in the opposite direction of the loss gradient to minimize error.
Learning rate controls step size: too large can overshoot the minimum, while too small makes training slow.
Backpropagation computes gradients efficiently using the chain rule across layers.
In practice, mini-batch stochastic gradient descent is preferred over full-batch gradient descent, though convergence guarantees differ under non-convex landscapes.
