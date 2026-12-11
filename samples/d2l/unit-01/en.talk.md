<!-- Talk file of the narrated English explainer of d2l unit 1 (sections 2.1-2.3), from notes.en.md and run/. -->
<!-- Build: just explainer ../d2l-notes/units/unit-01/notes.en.md --talk samples/d2l/unit-01/en.talk.md -->
Title: d2l unit 1: tensors, tidy data and linear algebra in PyTorch
Job: en-d2l-u01
Lang: en
Narrator: Nghiep | host.png

## Welcome
[points Dive into Deep Learning, unit 1 | 2.1 Data manipulation | 2.2 Data preprocessing | 2.3 Linear algebra | source Based on d2l.ai, CC BY-SA 4.0]
Host: Hello, and welcome to unit 1 of my notes on Dive into Deep Learning.
Host: The book is by Zhang, Lipton, Li and Smola, and it is free at d2l.ai.
Host: This video covers three sections of chapter 2.
Host: Data manipulation, data preprocessing, and linear algebra.
[points How this series works | I ran the book's PyTorch code myself | Every number on screen comes from that run | The voice is my own voice, cloned by AI | The notes are in English and Vietnamese]
Host: Here is how the series works.
Host: I ran the book's PyTorch code myself, on my own laptop.
Host: Every number you see on screen comes from that run.
Host: The voice you hear is my own voice, cloned by a local AI model.
Host: And the written notes are in English and in Vietnamese.
[points The run | Python 3.9.25 | torch 2.0.0+cu118, CUDA 11.8 | d2l 1.0.3 | 24 + 5 + 30 cells, no figure]
Host: First, the setup, because versions matter.
Host: Python 3.9, torch 2.0.0 built for CUDA 11.8, and d2l 1.0.3.
Host: The three sections ran as notebooks, without a screen.
Host: That was 24 cells, then 5, then 30, and none of them drew a figure.

## 2.1 The tensor
[points What is a tensor? | A box of numbers along axes | 1 axis: a vector | 2 axes: a matrix | More axes: a higher-order tensor]
Host: Let's start with section 2.1, data manipulation.
Host: Everything in deep learning is stored in a tensor.
Host: A tensor is a box of numbers, laid out along axes.
Host: With one axis, we call it a vector.
Host: With two axes, it is a matrix.
Host: With more than two, it is simply a higher-order tensor.
Host: A PyTorch tensor works like a NumPy array.
Host: But it can also run on a GPU, and it can track its own gradients.
[code run/2.1-ndarray.txt 7-18 | Create a tensor, count it, read its shape]
Host: Here is the first tensor of the book.
Host: The arange function gives the numbers from 0 up to, but not including, 12.
Host: We ask for float32, the usual type for deep learning.
Host: The numel method counts every element. It printed 12.
Host: And the shape printed torch.Size of 12: one axis, twelve long.
[code run/2.1-ndarray.txt 20-25 | reshape: the same 12 numbers, 3 rows of 4]
Host: Now we reshape it into 3 rows and 4 columns.
Host: The numbers stay in the same order. Only the layout changes.
Host: Remember this tensor. It will surprise us in a minute.
[code run/2.1-ndarray.txt 27-35 | zeros: 2 blocks of 3 rows and 4 columns]
Host: We can also fill a tensor with zeros.
Host: A shape of 2, 3, 4 means two blocks, each with three rows of four.
[code run/2.1-ndarray.txt 47-57 | Random numbers, and a tensor from a Python list]
Host: The randn function draws random numbers from a standard normal.
Host: Mine started with minus 1.1202. Yours will differ on every run.
Host: And the tensor function turns a nested Python list into a tensor.

## Indexing and slicing
[code run/2.1-ndarray.txt 62-66 | Read a row, read a slice]
Host: Next, reading parts of a tensor.
Host: The index minus 1 means the last row: 8, 9, 10, 11.
Host: The slice 1 to 3 gives rows 1 and 2. The end is not included.
[code run/2.1-ndarray.txt 68-73 | Write one element]
Host: We can also write. Here element 1, 2 becomes 17.
Host: Row index first, then the column index.
[code run/2.1-ndarray.txt 75-80 | Write a whole slice]
Host: And here, rows 0 and 1, every column, all become 12.
Host: Keep an eye on those twelves.

## Operations
[code run/2.1-ndarray.txt 91-99 | Elementwise operations]
Host: Operations work element by element on tensors of the same shape.
Host: x is 1, 2, 4, 8, and y is all twos.
Host: Plus gives 3, 4, 6, 10.
Host: Times gives 2, 4, 8, 16.
Host: Divide gives 0.5, 1, 2, 4.
Host: And power gives 1, 4, 16, 64.
[code run/2.1-ndarray.txt 101-113 | Concatenate along rows, or along columns]
Host: The cat function joins two tensors.
Host: With dim 0, it stacks the rows: 6 rows of 4.
Host: With dim 1, it puts them side by side: 3 rows of 8.
[code run/2.1-ndarray.txt 115-123 | Compare, and sum everything]
Host: A comparison gives a tensor of true and false, element by element.
Host: And sum adds every element. Here it printed 66.

## Broadcasting and memory
[code run/2.1-ndarray.txt 128-141 | Broadcasting: a column plus a row]
Host: What if the shapes do not match? Then PyTorch broadcasts.
Host: Here a is a column of 3, and b is a row of 2.
Host: PyTorch copies the column sideways, and the row downwards.
Host: Both become 3 by 2, and then they are added.
Host: The result is 0, 1, then 1, 2, then 2, 3.
[code run/2.1-ndarray.txt 146-150 | Y = Y + X makes a new tensor]
Host: Now, memory. This line looks harmless: Y equals Y plus X.
Host: But it builds a new tensor, and points the name Y at it.
Host: The check printed False: the old memory is gone.
[code run/2.1-ndarray.txt 152-164 | Write in place: the memory stays]
Host: To reuse memory, write into the tensor you already have.
Host: Z with a colon, assigned X plus Y, printed the same id twice.
Host: And X plus-equals Y printed True. It stayed in place.
[code run/2.1-ndarray.txt 167-178 | To NumPy and to Python numbers]
Host: Tensors convert easily to NumPy and back.
Host: And a tensor with one element becomes a plain Python number.
Host: The item method gave 3.5, and int gave 3.

## The surprise in the run
[code run/2.1-ndarray.txt 85-89 | torch.exp(x): why so many equal numbers?]
Host: Now the surprise I promised.
Host: Earlier in the run, I computed the exponential of x.
Host: x was 0 to 11, so I expected e to the 0, up to e to the 11.
Host: Instead, the first eight numbers are all 162754.7969.
Host: That is e to the 12, eight times.
Host: The last four are 2980.9580 up to 59874.1406.
Host: That is e to the 8, up to e to the 11.
[flow Why x changed | x: 12 numbers in memory -> X is a view of x, X[:2] = 12 writes 12 -> x shows the twelves too]
Host: So who changed x? We never wrote to x.
Host: The answer: reshape gave us a view, not a copy.
Host: X and x share one block of memory.
Host: When we wrote 12 into the first two rows of X, x changed too.
Host: The first eight numbers of x became 12.
[code run/mistakes.txt 1-6 | Check it: a view shares memory, a clone does not]
Host: The data pointer of X equals the one of x: True.
Host: After clone, it is False. Clone makes a real copy.
[points Common mistake 1 | reshape and slices are views | Writing through a view changes the original | Need a copy? Call clone()]
Host: So, common mistake number one.
Host: Thinking that reshape, or a slice, makes a copy.
Host: Writing through a view changes the original.
Host: If you need an independent copy, call clone.

## 2.2 Data preprocessing
[points Section 2.2: from a table to tensors | Read a CSV file with pandas | Turn categories into 0/1 columns | Fill the missing numbers | Convert to tensors]
Host: Section 2.2 is data preprocessing.
Host: Real data comes as a table, with gaps and text columns.
Host: But a model only eats tensors of numbers.
[code run/2.2-pandas.txt 4-14 | Write a tiny CSV file: 4 houses]
Host: The book writes a tiny file of 4 houses.
Host: Each house has a number of rooms, a roof type, and a price.
Host: NA marks a value that is missing.
[code run/2.2-pandas.txt 16-25 | Read it with pandas]
Host: Pandas reads the file into a table.
Host: The missing values show up as NaN, not a number.
Host: The prices run from 106000 to 178100.
[code run/2.2-pandas.txt 28-38 | Split, then one-hot the roof type]
Host: The first two columns are the inputs. The price is the target.
Host: Then get_dummies turns the roof type into 0 and 1 columns.
Host: This is called one-hot encoding.
Host: With dummy_na set to true, a missing roof gets its own column.
[code run/2.2-pandas.txt 40-47 | Fill the gaps with the mean]
Host: Now the missing room counts. We fill them with the mean.
Host: The known values are 2 and 4, so the mean is 3.
Host: Both gaps became 3.0. This is called imputation.
[code run/2.2-pandas.txt 50-62 | Convert to tensors]
Host: Last step: convert to tensors.
Host: X has 4 rows and 3 columns. y holds the 4 prices.
Host: But look at the dtype: torch.float64.
[code run/mistakes.txt 9-10 | float64 data in a float32 layer]
Host: That is common mistake number two.
Host: PyTorch layers use float32 by default.
Host: I fed this float64 X into a linear layer, and it failed.
Host: The error says mat1 and mat2 must have the same dtype.
Host: The fix is short: call float on X before training.
[points One more trap | Fill with the mean of the training data only | Otherwise test data leaks into training]
Host: One more trap for later.
Host: When you split into training and test sets, use the training mean.
Host: Otherwise, the test data leaks into training.

## 2.3 Scalars, vectors, matrices
[points Section 2.3: linear algebra | Scalars: 0 axes | Vectors: 1 axis | Matrices: 2 axes | Tensors: any number of axes]
Host: Section 2.3 is linear algebra, the language of neural networks.
Host: Scalars, vectors, matrices and tensors are all tensors.
Host: They just have zero, one, two, or more axes.
[code run/2.3-linear-algebra.txt 10-15 | Scalars]
Host: Scalars first. x is 3, and y is 2.
Host: We get 5, 6, 1.5 and 9.
[code run/2.3-linear-algebra.txt 20-35 | A vector: index, length, shape]
Host: A vector is a list of numbers: here 0, 1, 2.
Host: Index 2 gives the last element, 2.
Host: Its length is 3, and its shape is torch.Size of 3.
[code run/2.3-linear-algebra.txt 40-50 | A matrix and its transpose]
Host: A matrix has rows and columns. This one is 3 rows by 2 columns.
Host: The transpose, written dot T, swaps rows and columns.
Host: Now it is 2 rows by 3 columns.
[code run/2.3-linear-algebra.txt 52-57 | A symmetric matrix equals its transpose]
Host: Some matrices equal their own transpose.
Host: We call them symmetric. The check is true everywhere.
[code run/2.3-linear-algebra.txt 62-70 | A tensor with 3 axes]
Host: And with 24 numbers we can build a tensor with 3 axes.
[code run/2.3-linear-algebra.txt 75-87 | Copy with clone; multiply element by element]
Host: Here clone gives B a copy of A, in new memory.
Host: A times B multiplies element by element.
Host: We get the squares: 0, 1, 4, 9, 16, 25.
Host: This elementwise product has a name: the Hadamard product.

## Reduction
[code run/2.3-linear-algebra.txt 110-120 | Sum along an axis removes that axis]
Host: Now reductions. A is 2 by 3, and its total sum is 15.
Host: We can also sum along one axis.
Host: Summing over axis 0 removes the rows. The shape becomes 3.
Host: Summing over axis 1 removes the columns. The shape becomes 2.
Host: The rule: the axis you sum over disappears.
[code run/2.3-linear-algebra.txt 126-132 | The mean, overall and per column]
Host: The mean works the same way.
Host: The overall mean is 2.5, the sum divided by the count.
Host: The mean over axis 0 gives one value per column: 1.5, 2.5, 3.5.
[code run/2.3-linear-algebra.txt 137-147 | keepdims: keep the axis, then divide row by row]
Host: Sometimes we want to keep the axis.
Host: With keepdims set to true, the shape is 2 by 1, not just 2.
Host: The row sums are 3 and 12.
Host: Because the axis is kept, A divided by these sums broadcasts row by row.
[code run/mistakes.txt 7-8 | Without keepdims: a shape error]
Host: Common mistake number three.
Host: Without keepdims, the sums have shape 2, and the division fails.
Host: PyTorch tries to match the 2 sums with the 3 columns.
Host: With a square matrix it would not fail. It would be silently wrong.
[code run/2.3-linear-algebra.txt 149-152 | Cumulative sum]
Host: The cumulative sum keeps every axis.
Host: Down axis 0, the second row becomes 3, 5, 7.

## Products and norms
[code run/2.3-linear-algebra.txt 157-164 | The dot product]
Host: Now the products.
Host: The dot product multiplies two vectors element by element, then adds.
Host: x is 0, 1, 2, and y is all ones. The dot product is 3.
[code run/2.3-linear-algebra.txt 169-171 | Matrix times vector]
Host: A matrix times a vector takes a dot product with every row.
Host: A is 2 by 3, x has 3 elements, and the result has 2: 5 and 14.
Host: The at sign does the same, and it is what you see in most code.
[code run/2.3-linear-algebra.txt 176-182 | Matrix times matrix]
Host: A matrix times a matrix repeats that for every column.
Host: 2 by 3, times 3 by 4, gives 2 by 4.
Host: The inner sizes must match: 3 and 3.
[points Star or at? | A * B: element by element, same shapes | A @ B: the matrix product, inner sizes match | (2, 3) @ (3, 4) gives (2, 4)]
Host: Star multiplies element by element.
Host: The at sign is the matrix product.
[code run/2.3-linear-algebra.txt 187-198 | Norms: the size of a vector]
Host: Last, norms. A norm measures how big a vector is.
Host: For u equal to 3 and minus 4, the L2 norm is 5.
Host: That is the square root of 9 plus 16.
Host: The L1 norm adds absolute values: 3 plus 4 is 7.
Host: For a matrix of ones, 4 by 9, the Frobenius norm is 6.
Host: That is the square root of 36 ones.

## Self-check and recap
[points Question 1 | A has shape (2, 3) | Shape of A.sum(axis=1)? | And with keepdims=True?]
Host: Time to check yourself. Pause the video if you like.
Host: Question one. A has shape 2 by 3.
Host: What is the shape of its sum over axis 1, with and without keepdims?
Host: Answer: shape 2 without keepdims, and 2 by 1 with it.
[points Question 2 | x = torch.arange(12) | X = x.reshape(3, 4) | X[0, 0] = 17 | What is x[0] now?]
Host: Question two. We reshape x into X.
Host: Then we set the first element of X to 17.
Host: What is the first element of x now?
Host: Answer: also 17, because X is a view of x.
[points Question 3 | A table has a text column and gaps | What two steps come before torch.tensor?]
Host: Question three. A table has a text column and some gaps.
Host: Which two steps come before you convert it to a tensor?
Host: Answer: one-hot the categories, and fill the gaps.
[points What to remember | Check the shape first | Views share memory: clone() copies | keepdims=True keeps an axis for broadcasting | A * B is elementwise, A @ B is the matrix product]
Host: To sum up unit 1.
Host: When code breaks, check the shapes first.
Host: Views share memory. Clone makes a copy.
Host: Keepdims keeps an axis, so a sum can broadcast back.
Host: Star is elementwise, and the at sign is the matrix product.
[points Next: unit 2 | 2.4 Calculus | 2.5 Automatic differentiation | 2.6 Probability and statistics | 2.7 Documentation]
Host: Next time, unit 2: calculus, automatic differentiation and probability.
Host: The video script and its fact check are linked in the description.
Host: Thanks for learning with me. See you in unit 2.
