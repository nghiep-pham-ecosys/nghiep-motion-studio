# Plug flow reactor, mixer and splitter in process-sim-lab (episode 2)

39 scenes, 2400 words (about 16.0 min at 150 words per minute).

## Intro

**Narrator** (intro): Welcome back to process-sim-lab from scratch. This is episode two of the series. Last time we built the stirred-tank reactor. Today we open three more units from the same code base. The first is the plug flow reactor, or P F R for short. The other two are small, but they are everywhere: the mixer and the splitter. All three came in one pull request, with eighteen tests. By the end, you will know why a tube beats a tank. You will also know how to check a mixer and a splitter.

**Guest** (ask-look): So what does a plug flow reactor actually look like?

## The tube

**Narrator** (tube): Picture a long tube instead of a tank. The liquid feed enters at one end and leaves at the other. There is no stirrer. Each thin slice of liquid moves down the tube like a piston. It does not mix with the slice ahead of it, or with the slice behind it. As a slice travels, the reaction turns A into product. So the amount of A falls along the tube. In the picture, the dark blue at the inlet fades towards the outlet.

**Narrator** (plug): This is the opposite of perfect mixing. In the stirred tank, a fresh drop is diluted at once. It falls into a pool that has already reacted. In the tube, every slice starts with the full feed concentration. It reacts fast near the inlet, where A is high. It reacts slowly near the outlet, where little A is left. Every slice spends exactly the same time in the tube. That time is again tau, the volume divided by the flow.

**Guest** (ask-assume): Does the tube model assume the same things as the tank?

## Assumptions

**Narrator** (assumptions): Almost the same. Steady state, and a fixed temperature. A constant volumetric flow, because the liquid density does not change. One reaction from A to B, which does not run backwards. One mole of B forms for each mole of A that reacts. The rate is first order, k times the concentration. And one new assumption: plug flow. There is no mixing along the tube, and no difference across it.

## The mole balance

**Narrator** (balance): The tank had one balance for its whole volume. The tube needs a balance on one thin slice of the volume. What flows into the slice equals what flows out, plus what reacts inside it. So the change of F A along the volume is minus k times C A, the concentration. The concentration is still F A divided by the flow. Separate the variables, and integrate from the inlet to the outlet. F A equals F A zero, times e to the power of minus k tau.

**Guest** (ask-conversion): And the conversion?

**Narrator** (conversion): The conversion is one minus e to the minus k tau. The Damkohler number is k tau, exactly as in the tank. So once again, the conversion depends only on the Damkohler number. Only the shape of the curve is different. For the tank, it was Da over one plus Da. For the tube, it is one minus e to the minus Da.

**Narrator** (halflife): The first test picks a case you can check in your head. It sets k tau equal to the natural log of two. Then e to the minus k tau is one half, so the conversion is one half. The test uses a volume of one cubic meter. The flow is zero point zero one cubic meters per second. So tau is one hundred seconds. The feed carries ten moles of A per second. Five of them leave the tube unreacted.

## The code

**Narrator** (code-func): Here is the function, isothermal P F R first order. Put it next to the tank from episode one. It is almost the same code. Tau is the volume over the flow. The Damkohler number is the rate constant times tau. Only the conversion line changes. The rest is the same bookkeeping. The reacted flow is taken from A, and added to the product. The outlet keeps the feed temperature and pressure. The result has the same four fields. They are the outlet, the conversion, the space time and the Damkohler number.

**Guest** (ask-expm1): Why does that line call e x p m one, and not just one minus the exponential?

**Narrator** (expm1): Because of rounding. When the Damkohler number is tiny, e to the minus Da is very close to one. Subtracting two numbers that are almost equal throws away most of the digits. Take a Damkohler number of ten to the minus twelve. The plain formula is off by about two parts in a hundred thousand. The function e x p m one computes e to the x, minus one, directly. So it keeps full precision. A test checks this case to eleven decimal places.

**Narrator** (checks): Before any of this, the function checks its inputs, exactly like the tank. The rate constant must be zero or more. The volume and the flow must be above zero. The reactant must be in the feed. And the product must be a different component. Each bad input raises a value error with a clear message. A test feeds in all five bad cases.

## Tube versus tank

**Guest** (ask-compare): Can we run the tube on the same numbers as the tank from episode one?

**Narrator** (example): Yes, and that is the best way to compare them. The feed is again ten moles of A per second, and fifty of water. It is at three hundred and thirty kelvin. The rate constant is zero point zero one per second. The volume is two cubic meters. The flow is zero point zero zero four cubic meters per second. We call both functions with exactly the same arguments.

**Narrator** (example-numbers): Tau is five hundred seconds, and the Damkohler number is five, as before. The tank converted five sixths, about eighty three point three percent. The tube converts about ninety nine point three percent. Now look at the A that is left. The tank lets one point six seven moles per second through. The tube lets only zero point zero six seven through. That is about twenty five times less unreacted A, from the same volume.

**Narrator** (profile): This chart shows why. It follows the fraction of A left, from the inlet to the outlet. In the tube, it falls smoothly. It reaches zero point zero zero six seven at the outlet. In the tank, the whole volume sits at one value, one sixth. The reaction rate is k times the concentration. So the tank runs its whole volume at the low outlet rate. The tube runs most of its volume at a higher concentration. So it reacts faster.

## Sizing

**Guest** (ask-size): In episode one, the tank needed three point six cubic meters for ninety percent. What does the tube need?

**Narrator** (sizing): Turn the formula around again. One minus X equals e to the minus Da. So the Damkohler number is minus the natural log of one minus the conversion. For ninety percent, that is the natural log of ten. That is about two point three zero. With k at zero point zero one, tau is about two hundred and thirty seconds. With the same flow, the volume is about zero point nine two cubic meters. The pull request tests this target at a larger flow, zero point zero one. There it needs two point three zero cubic meters. The test checks ninety percent to nine decimal places.

**Narrator** (sizing-compare): Here are both reactors side by side. For ninety percent, the tank needs three point six cubic meters. The tube needs about zero point nine two. That is about three point nine times smaller. For ninety nine percent, the tank needs thirty nine point six cubic meters. The tube needs only about one point eight four. Now the tank is about twenty one and a half times bigger. The higher the target, the more the tube wins.

## Tanks in series

**Guest** (ask-series): Episode one said that tanks in series come close to the tube. Does the code actually check that?

**Narrator** (series): It does, in one of the P F R tests. The test uses a total Damkohler number of two. One tank converts two thirds. The tube converts about eighty six point five percent. Now split the same volume into N equal tanks. Two tanks give seventy five percent. Three give seventy eight point four. Ten give about eighty three point eight. A hundred give about eighty six point two. The bars climb towards the dashed line of the tube. But they never cross it.

**Narrator** (series-test): Here is the test. First it checks the two single reactors, to twelve and to nine decimal places. Then it chains two thousand calls of the tank function. Each tank gets one two-thousandth of the volume. The outlet of one tank is the feed of the next. After two thousand tanks, the conversion is still below the tube. But it is within two times ten to the minus four of it. When I ran it, the gap was about one point three five times ten to the minus four. A rule of thumb predicts the same gap. It is Da squared, times e to the minus Da, over twice the number of tanks.

## The mixer

**Guest** (ask-mixer): Now the mixer. Is there anything to it beyond adding numbers?

**Narrator** (mixer): Mostly adding, and that is the point. The test joins two streams. The first has two moles per second of A and one of B, at three bar. The second has three of A and four of C, at two bar. In the outlet, A is five, B is one and C is four, ten moles per second in total. So the mole fraction of A is exactly one half. The outlet pressure is two bar, the lower of the two.

**Narrator** (mixer-code): In the code, a loop adds each component flow into one dictionary. A component that only one inlet carries simply passes through. The outlet pressure is the minimum of the inlet pressures. Why the minimum? Without a pump or a compressor, streams can only meet at the lowest pressure. The mixer has no pump inside. So it takes the lowest one.

**Narrator** (mixer-temp): Temperature is the harder part. The library has no heat capacities yet, so it cannot do an energy balance. The mixer refuses to guess. If all inlets share one temperature, the outlet takes it. If they differ, you must pass the outlet temperature yourself. Otherwise it raises a value error. In the test, hot water at three hundred and sixty kelvin meets cold water. The cold water is at three hundred kelvin. Without a stated temperature, the call fails. Now state three hundred and thirty kelvin. The call returns two moles per second of water.

## The splitter

**Guest** (ask-splitter): And the splitter? It sounds like the mixer run backwards.

**Narrator** (splitter): Close. A splitter divides one stream into several, by fraction. The test feed has six moles per second of A, and four of B, ten in total. A quarter goes to a purge, and three quarters to a recycle. The purge gets one and a half of A, and one of B, per second. The recycle gets four and a half of A, and three of B, per second. Every outlet keeps the feed composition. Here A is sixty percent of each outlet, just as in the feed. The temperature and the pressure stay the same too.

**Narrator** (splitter-code): Here the checks matter more than the math. Each fraction must lie between zero and one. The fractions must add up to one, within ten to the minus nine. So zero point five and zero point six is rejected. Their sum is one point one. Zero point five and zero point four is rejected too. Even a value that is not a number fails the range check. After the checks, each outlet is the feed flow times its fraction.

**Narrator** (roundtrip): One test closes the loop. It splits the feed into three outlets. The fractions are zero point one, zero point three and zero point six. Then it mixes the three outlets back together. The result has six of A and four of B again, ten moles per second in total. A split followed by a mix gives back the feed. That is a mole balance you can see.

## Putting them together

**Guest** (ask-together): Can I chain these units myself, before we get to a full flowsheet?

**Narrator** (chain): Yes, each unit takes streams and returns streams. Here is a small chain I ran for this video. Two feeds meet in a mixer. One has six of A with twenty of water. The other has four of A with thirty of water. The mixer gives exactly the feed of our example, ten of A and fifty of water. Its pressure is the lower one, one and a half bar. The tube from before converts ninety nine point three percent. Then a splitter sends a quarter of the outlet to a purge. Every stream in this chain is the output of one function call.

**Narrator** (flowsheet): Later weeks build on these three units. In a flowsheet, their unit types are p f r, mixer and splitter. A mixer has one or more inlets, and a splitter has one outlet per fraction. The agent layer offers all three as tools for an AI agent. In the sizing output, a P F R reports its volume and its space time. Mixers and splitters have nothing to size. We will get to flowsheets with a recycle in episode five.

## Limits and recap

**Guest** (ask-limits): So what can these units not do?

**Narrator** (limits): They are simple on purpose. There is no energy balance, so the mixer needs the outlet temperature from you. The tube handles one first order reaction at one temperature. Its outlet keeps the feed pressure, so there is no pressure drop along the tube. And real tubes have some mixing along their length, which this model ignores. For those cases you need a bigger model. For learning, and for checking a design by hand, these few lines go a long way.

**Narrator** (recap): Let us recap. A plug flow reactor converts one minus e to the minus Da. At the same Damkohler number, it beats the stirred tank. The gap grows with the target. Tanks in series close that gap, and the code checks it with two thousand tanks. A mixer adds the flows and takes the lowest pressure. A splitter keeps the composition, and its fractions must add up to one.

**Narrator** (outro): The code and the eighteen tests are open on GitHub, in process-sim-lab. Try the example with a volume of one cubic meter. Predict both conversions before you run it. Next week, in episode three, we separate a liquid and a vapour in a flash drum. Thanks for watching.
