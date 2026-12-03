<!-- Talk file of the narrated English explainer of d2l unit 2 (sections 2.4-2.7), from notes.en.md and run/. -->
<!-- Build: just explainer ../d2l-notes/units/unit-02/notes.en.md --talk samples/d2l/unit-02/en.talk.md -->
Title: d2l unit 2: derivatives, autograd and probability in PyTorch
Job: en-d2l-u02
Lang: en
Narrator: Nghiep | host.png

## Welcome
[points Dive into Deep Learning, unit 2 | 2.4 Calculus | 2.5 Automatic differentiation | 2.6 Probability and statistics | 2.7 Documentation | source Based on d2l.ai, CC BY-SA 4.0]
Host: Hello, and welcome to unit 2 of my notes on Dive into Deep Learning.
Host: The book is by Zhang, Lipton, Li and Smola, and it is free at d2l.ai.
Host: This video covers four sections of chapter 2.
Host: Calculus, automatic differentiation, probability, and documentation.
[points How this series works | I ran the book's PyTorch code myself | Every number on screen comes from that run | The voice is my own voice, cloned by AI]
Host: As in unit 1, I ran the book's PyTorch code myself.
Host: Every number you see on screen comes from that run.
Host: And the voice you hear is my own voice, cloned by a local AI model.
[points The run | Python 3.9.25, torch 2.0.0+cu118, d2l 1.0.3 | 8 + 13 + 6 + 4 cells, about 19 s | 2 figures]
Host: The setup is the same as before.
Host: Python 3.9, torch 2.0.0 built for CUDA 11.8, and d2l 1.0.3.
Host: The four sections had 8, 13, 6 and 4 cells.
Host: They ran in about 19 seconds, and two of them drew a figure.
Host: Some cells draw random numbers, so your run will print other values.

## 2.4 Derivatives
[points Why calculus? | Training changes parameters to lower a loss | The derivative says which way to move | It is the slope of a function at a point]
Host: Let's start with section 2.4, calculus.
Host: Training a model means changing its parameters, so that a loss gets smaller.
Host: To know which way to change a parameter, we need its derivative.
Host: The derivative is the slope of a function at one point.
Host: We take a small step h, and divide the change in f by h.
Host: Then we let h shrink towards zero.
[code run/2.4-calculus.txt 14-24 | f(x) = 3x² - 4x, and the slope at x = 1]
Host: The book's function is f of x equals 3 x squared, minus 4 x.
Host: By hand, its derivative is 6 x minus 4.
Host: So at x equals 1, the slope is exactly 2.
Host: Now watch the numbers as h gets smaller.
Host: With h equal to 0.1, the estimate is 2.3.
Host: Then 2.03, then 2.003, and so on.
Host: The last line, with h equal to 0.00001, printed 2.00003.
Host: Each step ten times smaller makes the error ten times smaller.
Host: In fact, for this function the error is exactly 3 times h.

## The tangent line
[code run/2.4-calculus.txt 29-38 | Plot helpers saved into the d2l package]
Host: Next, the book writes a few small plotting helpers.
Host: They are saved into the d2l package, so later chapters can reuse them.
Host: One sets the figure size, another sets the axes and the legend.
[code run/2.4-calculus.txt 78-82 | Plot f and its tangent line at x = 1]
Host: Then it plots f, together with a straight line.
Host: The line has slope 2, and passes through f of 1, which is minus 1.
Host: So the line is y equals 2 x minus 3.
[image run/2.4-calculus-fig1.png | f(x) and its tangent line at x = 1]
Host: Here is the figure from my run.
Host: The dashed line touches the curve at x equals 1, and only there.
Host: That line is the tangent, and its slope is the derivative.

## Gradients and the chain rule
[points From one input to many | Partial derivative: change one input, keep the rest | Gradient: the vector of all partial derivatives | Gradient of xᵀAx is (A + Aᵀ)x | Gradient of ‖x‖² is 2x]
Host: A real model has millions of parameters, not one.
Host: A partial derivative changes one input, and keeps the others fixed.
Host: Put all the partial derivatives in a vector, and you get the gradient.
Host: The book lists a few rules for vectors.
Host: For example, the gradient of x transpose A x is A plus A transpose, times x.
Host: And the gradient of the squared norm of x is simply 2 x.
[code run/worked.txt 2-6 | Check the rule with autograd]
Host: I checked that rule with PyTorch.
Host: A is 1, 2, 3, 4, and x is 1 and minus 1.
Host: Autograd's gradient and the formula both printed minus 3, minus 3.
[flow The chain rule | x -> u = g(x) -> y = f(u) -> dy/dx = dy/du · du/dx]
Host: Now the chain rule, the heart of deep learning.
Host: A network is a chain of functions: x gives u, and u gives y.
Host: The chain rule says: multiply the derivatives along the chain.
Host: Automatic differentiation does exactly this, for every parameter.

## Common mistake 1
[code run/mistakes.txt 2-10 | A smaller h is not always better]
Host: Common mistake number one.
Host: Thinking that a smaller h always gives a better derivative.
Host: In float64, h of ten to the minus eight gave 2.00000.
Host: But h of ten to the minus twelve gave 2.00018. Worse!
Host: In float32, the PyTorch default, it goes wrong much sooner.
Host: With h of ten to the minus five, I got 2.00272, not 2.00003.
Host: We subtract two numbers that are almost equal, and lose precision.
Host: That is one reason deep learning uses exact gradients from autograd.

## 2.5 Automatic differentiation
[points Section 2.5: autograd | requires_grad: record every operation | The records form a computational graph | backward() walks the graph with the chain rule | The gradient lands in .grad]
Host: On to section 2.5, which is about autograd.
Host: Working out derivatives by hand is slow, and easy to get wrong.
Host: So PyTorch records every operation on a tensor that asks for gradients.
Host: Those records form a computational graph.
Host: Calling backward walks that graph backwards, with the chain rule.
Host: And the gradient lands in the grad attribute of the tensor.
[code run/2.5-autograd.txt 10-23 | Ask for gradients, then compute y = 2xᵀx]
Host: Here x is 0, 1, 2, 3.
Host: We switch on requires grad. The grad attribute starts as None.
Host: y is 2 times the dot product of x with itself.
Host: That is 2 times 0 plus 1 plus 4 plus 9, which is 28.
Host: Note the grad function in the output: the graph remembers the last step.
[code run/2.5-autograd.txt 25-32 | backward() fills x.grad]
Host: After backward, x dot grad is 0, 4, 8, 12.
Host: By hand, the gradient of 2 x transpose x is 4 x.
Host: And the check prints true four times.

## Zeroing, vectors and detach
[code run/2.5-autograd.txt 34-39 | Reset the gradient, then a new function]
Host: Before a new function, we reset the gradient with zero underscore.
Host: For y equal to the sum of x, the gradient is all ones.
[code run/2.5-autograd.txt 44-49 | backward() on a vector needs a gradient argument]
Host: backward needs a scalar result.
Host: Here y is x times x, a vector of four numbers.
Host: So we pass a vector of ones, which is the same as summing y first.
Host: The gradient is 0, 2, 4, 6: that is 2 x.
[code run/2.5-autograd.txt 54-68 | detach(): a value that autograd treats as a constant]
Host: Sometimes we want part of a computation to count as a constant.
Host: detach gives u, with the same values as y, but cut out of the graph.
Host: z is u times x. So the gradient of z is just u, not 3 x squared.
Host: The check prints true four times.
Host: And y itself still has its graph: its gradient is still 2 x.

## Control flow and mistake 2
[code run/2.5-autograd.txt 73-82 | Loops and ifs are fine: the graph is built as the code runs]
Host: The graph is built while the code runs, so loops and ifs are fine.
Host: This function doubles b until its norm reaches 1000, then picks a branch.
[code run/2.5-autograd.txt 84-91 | The gradient of a function with a loop]
Host: a is a random number, and d is f of a.
Host: For a fixed path, d is just some number k times a.
Host: So the gradient should be d divided by a, and the check prints true.
[code run/mistakes.txt 11-19 | Forgetting to zero the gradient]
Host: Common mistake number two: forgetting to zero the gradient.
Host: I ran backward twice in a loop, without zero underscore.
Host: The gradient printed 0, 8, 16, 24: twice the true value.
Host: In a training loop, every step would get bigger and bigger.
Host: And calling backward on a vector raises an error.
Host: It says grad can be implicitly created only for scalar outputs.

## 2.6 Tossing coins
[points Section 2.6: probability | Models never see all the data | Estimate a probability by counting | More samples, closer to the truth]
Host: Section 2.6 is probability and statistics.
Host: A model never sees all the data, so its answers are uncertain.
Host: Probability is the language for that uncertainty.
Host: The book starts simply, by tossing a fair coin.
[code run/2.6-probability.txt 14-24 | 100 tosses, two ways]
Host: With plain Python, 100 tosses gave 50 heads and 50 tails.
Host: PyTorch's Multinomial does the same in one call: 51 and 49.
[code run/2.6-probability.txt 26-33 | From counts to frequencies]
Host: Dividing by 100 gives frequencies. One run gave 0.45 and 0.55.
Host: With 10000 tosses, the frequencies were 0.4999 and 0.5001.
Host: Much closer to the true value, 0.5.
[image run/2.6-probability-fig1.png | Running estimates over 10000 tosses]
Host: The book then tosses one coin 10000 times, and plots the running estimate.
Host: At first, the two curves jump around wildly.
Host: Then they settle on the dashed line at 0.5.
Host: This is the law of large numbers.
Host: The error shrinks like one over the square root of n.

## Bayes' theorem
[points Joint, marginal, conditional | Joint: P(A, B), both at once | Marginal: sum the other variable out | Conditional: P(A given B), A once B is known | Bayes: P(A given B) = P(B given A) P(A) / P(B)]
Host: With two random variables, we need a few more words.
Host: The joint probability is the chance of both at once.
Host: Summing one variable out gives the marginal probability.
Host: The conditional probability is the chance of A, once we know B.
Host: And Bayes' theorem turns a conditional probability around.
[code run/worked.txt 7-10 | A rare disease and one test]
Host: The book's example is a medical test.
Host: The disease affects 0.0015 of people.
Host: The test never misses a sick person.
Host: But it gives a false alarm to 1% of healthy people.
Host: The chance of a positive test is 0.011485.
Host: So after one positive test, the chance of being ill is only 0.1306.
Host: Most positives are false alarms, because the disease is so rare.
[code run/worked.txt 11-15 | A second, independent test]
Host: Now a second, weaker test, independent of the first.
Host: It finds 0.98 of sick people, and has a false alarm rate of 0.03.
Host: If both tests are positive, the chance of being ill is 0.8307.
Host: Two weak pieces of evidence together tell us a lot.

## Expectation and mistake 3
[code run/worked.txt 16-20 | Expected return and variance of an investment]
Host: Two numbers summarize a random variable.
Host: The expectation is the average, weighted by the probabilities.
Host: An investment returns nothing with 0.5, 2 times with 0.4, and 10 times with 0.1.
Host: The expected return is 1.8.
Host: The variance measures the spread around it. It printed 8.36.
Host: Its square root, the standard deviation, is 2.8914. A risky bet.
[code run/mistakes.txt 20-27 | Few samples, big spread]
Host: Common mistake number three: trusting a frequency from few samples.
Host: I repeated each experiment 1000 times.
Host: With 10 tosses, the share of heads went from 0 all the way to 1.
Host: With 100 tosses, from 0.330 to 0.680.
Host: With 10000 tosses, only from 0.483 to 0.516.
Host: The same holds for an accuracy measured on a small test set.

## 2.7 Documentation
[points Section 2.7: read the docs | dir(module): the names inside | help(function): arguments and examples | In a notebook: torch.ones? and torch.ones??]
Host: Section 2.7 is short: how to look things up.
Host: Nobody remembers every function.
Host: dir lists the names inside a module.
Host: help prints the documentation of a function.
Host: In a notebook, one question mark shows the help, and two also show the code.
[code run/2.7-lookup-api.txt 17-30 | help(torch.ones): the signature and what it returns]
Host: Here is help for torch dot ones.
Host: The signature shows size first, then keyword arguments like dtype and device.
Host: It returns a tensor filled with the value 1.
[code run/mistakes.txt 28-30 | dir() also lists private names]
Host: One trap: dir also lists Python's internal names.
Host: Of the 120 names in torch distributions, 110 do not start with an underscore.
Host: And read the docs for the version you installed: here, torch 2.0.0.

## Self-check and recap
[points Question 1 | x = [0, 1, 2, 3] | y = 2 * torch.dot(x, x) | What is x.grad after y.backward()?]
Host: Time to check yourself. Pause the video if you like.
Host: Question one. x is 0, 1, 2, 3, and y is 2 times x dot x.
Host: What is the gradient of x after backward?
Host: Answer: 4 x, which is 0, 4, 8, 12.
[points Question 2 | You call backward() twice | You forget x.grad.zero_() | What happens to x.grad?]
Host: Question two. You call backward twice, and forget to zero the gradient.
Host: What happens?
Host: Answer: the gradients add up, so you get twice the true value.
[points Question 3 | A test never misses the disease | Its false alarm rate is 1% | Why is P(ill given positive) only 0.1306?]
Host: Question three. A test never misses, and rarely gives false alarms.
Host: Why is a positive result still probably a false alarm?
Host: Answer: the disease is rare, so false alarms outnumber the sick.
[points What to remember | A gradient is a vector of slopes | autograd builds the graph as code runs | Zero the gradient before each backward() | detach() makes a constant | Frequencies need many samples]
Host: To sum up unit 2.
Host: A gradient is a vector of slopes, and the chain rule multiplies them.
Host: Autograd builds the graph while your code runs.
Host: Zero the gradient before each new backward.
Host: Detach turns a value into a constant.
Host: And a frequency needs many samples before you trust it.
[points Next: unit 3 | 3.1 Linear regression | 3.2 Object-oriented design | 3.3 Synthetic regression data]
Host: Next time, unit 3: our first model, linear regression.
Host: The book is linked in the description.
Host: Thanks for learning with me. See you in unit 3.
