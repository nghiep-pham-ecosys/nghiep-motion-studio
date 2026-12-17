<!-- Talk file of the narrated explainer for flash-drum.md (next to this file): ledger entry psl-sizing-json. -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/explainer-2026-12-25/flash-drum.md --talk samples/explainer-2026-12-25/flash-drum.talk.md -->
<!-- Thumbnail: "21 cm wide" / "Full in 58 seconds" -->
Title: Size a Flash Drum in Python (Souders-Brown)
Job: en-2026-12-25-flash-drum-explainer
Lang: en
Narrator: Nghiep | @host
Hook: Size a flash drum in Python with the Souders-Brown equation, and the answer is 21 cm wide. Then I checked the liquid,
  and it would fill that drum in 58 seconds.
Bullets:
- The one question behind the size of a drum, how fast may the gas rise
- The Souders-Brown equation by hand, then the same numbers in Python
- Why twice the gas needs a drum only 1.41 times wider
- The K factor, and two sources that do not agree
- The check that my code leaves out, and what it does to the size
SummaryVI: Tính kích thước bình flash bằng Python với công thức Souders-Brown, kết quả là đường kính 21 cm. Nhưng phần lỏng
  sẽ làm đầy bình đó chỉ trong 58 giây. Video tính tay từng bước, đối chiếu với code, thử đổi từng thông số, rồi cho thấy
  vì sao giữ lỏng 5 phút cần bình rộng 45 cm.
Links:
- The merged work: https://github.com/nghiep-pham-ecosys/process-sim-lab/pull/35
- The worked example: https://github.com/nghiep-pham-ecosys/process-sim-lab/blob/main/docs/flowsheet-worked-example.md
Sources:
- Souders-Brown equation: https://en.wikipedia.org/wiki/Souders%E2%80%93Brown_equation

## One drum, two jobs
Short: This drum is full in 58 seconds | The equation sized the drum for the gas, and nobody asked the liquid. | Công thức tính bình theo khí, còn phần lỏng thì chưa ai hỏi tới.
[image drum.png | A flash drum: gas up, liquid down | source drum.typ, drawn by code]
Host: Gas and liquid come in on the left. Gas leaves at the top.
Host: Liquid leaves at the bottom. How wide must this drum be?
Host: My Python code says: 21 centimetres.
Host: The equation is right, and the tests are green.
Host: But the liquid would fill this drum in 58 seconds.
[points The way there | One question about the gas | The equation, by hand | The same thing in Python | One input at a time | The part that the code does not check]
Host: We get to the 21 centimetres step by step.
Host: First by hand, then with my small library for process simulation.
Host: Then I change the inputs, one at a time.
Host: And then we ask the liquid.

## How fast may the gas rise?
[flow What "flash" means | hot liquid under pressure -> the pressure drops -> a part of it boils -> gas and liquid, mixed]
Host: First, the name. Take a hot liquid under pressure, and let the pressure drop.
Host: A part of it boils at once. That is called a flash.
Host: Now you have gas and liquid, mixed together, in one pipe.
Host: The drum has to separate them again.
[image drum.png | Too fast, and the drops go up too | source drum.typ, drawn by code]
Host: Look at the space above the liquid.
Host: The gas rises, and it carries small drops of liquid.
Host: If it rises slowly, the drops fall back down.
Host: If it rises too fast, it takes them along, out of the top.
Host: Then you have liquid in your gas line, and nobody wants that.
Host: A wider drum makes the gas slower. So that is the whole game.
Host: Find the highest speed that still lets the drops fall.
[points The Souders-Brown equation | u_max = K x sqrt((liquid density - gas density) / gas density) | Heavier liquid: the gas may be faster | Heavier gas: it must be slower | K: from experience, not from theory | source Wikipedia: Souders-Brown equation]
Host: This is the equation of Souders and Brown. It is from 1934.
Host: It compares two densities: the liquid and the gas.
Host: If the liquid is much heavier, the drops fall well.
Host: Then the gas may be faster.
Host: And in front there is a factor called K.
Host: It stands for everything else, like the size of the drops.
Host: You do not derive it. You look it up.

## By hand
[points The gas in the example | 2.5 mol/s, at 330 K and 2 bar | Density: 3.67 kg/m3 | Flow: about 34 litres per second | source flash-drum.md]
Host: Let's do it by hand. The numbers are an example.
Host: The gas is 2.5 moles per second, at 330 kelvin and 2 bar.
Host: The ideal gas law gives the density: 3.67 kilograms per cubic metre.
Host: And it gives the flow: about 34 litres every second.
[flow From the speed to the size | 1.03 m/s -> area 0.0333 m2 -> 21 cm wide -> 82 cm high]
Host: A cubic metre of the liquid weighs 800 kilograms. And K is 0.07.
Host: So the highest speed is 1.03 metres per second.
Host: That is about the speed of a slow walk.
Host: Now divide the flow by the speed, and you have the area.
Host: From the area, you get the diameter: 21 centimetres.
Host: The height is a design choice. Here it is 4 times the width.
Host: So we have a drum of 82 centimetres, with 27 litres inside.

## The same in Python
[code sizing_excerpt.py 3-13 hl 11-12 | process-sim-lab: the drum sizing (excerpt)]
Host: This is the code from my library, unchanged.
Host: You can read it next to the hand calculation.
Host: First the density, from the ideal gas law.
Host: Then a check that I like: the liquid must be heavier than the gas.
Host: If it is not, the drum makes no sense, and the code stops.
Host: Then the flow, the speed, and the diameter. One line for each.
[output unit_slip.expected 1 | unit_slip.py: grams in place of kilograms]
Host: That check looks trivial. But I tried a classic mistake on it.
Host: I gave the molar masses in grams, and the library wants kilograms.
Host: The gas is now 1000 times too heavy. Heavier than the liquid.
Host: And the code stops, with both numbers in the message.
Host: It was not written to catch a wrong unit. It catches this one anyway.
[output drum_demo.expected 1-3 | drum_demo.py: the example drum]
Host: And here is the output. 20.6 centimetres.
Host: The same number as by hand.
[code test_excerpt.py 3-11 hl 8-8 | The test, with the hand calculation in it]
Host: The library has a test for exactly this case.
Host: The comment lines are the hand calculation, step by step.
Host: Under them, the test compares the code with those numbers.
Host: If I change the equation by accident, this turns red.
Host: A test like that is boring, and I trust it more than a clever one.

## A size that a program can read
[output json_check.txt 1-9 hl 2-2 | The size of the drum in the JSON result]
Host: In the project, this drum is part of a bigger flowsheet.
Host: There is a mixer, a reactor, the drum, and a loop back to the start.
Host: The change that I merged in November writes each size into the result.
Host: It is plain JSON, so a drawing script could read it later.
[output json_check.txt 11-16 hl 16-16 | The checker on a good file, and on a broken copy]
Host: And there is a checker for that file.
Host: The real result is valid.
Host: Then I made a broken copy, with a width below zero.
Host: The checker refuses it, and names the exact place.
Host: Remember this word: valid. It will look different in a minute.

## Change one input
Short: Twice the gas, but not twice the drum | The area doubles, so the diameter grows only 1.41 times. | Lưu lượng khí gấp đôi, đường kính chỉ tăng 1,41 lần.
[chart Width of the drum, in cm | The example = 20.6 (20.6) | Twice the gas flow = 29.1 (29.1) | Half the pressure = 24.5 (24.5) | K of 0.107 = 16.6 (16.6) | source drum_demo.expected]
Host: Now I change one thing at a time.
Host: Twice the gas flow. Does the drum get twice as wide?
Host: No. It goes from 20.6 to 29.1 centimetres.
Host: The area doubles. The width grows with the square root.
Host: That is 1.41 times.
Host: Half the pressure also makes it wider: 24.5.
Host: The gas is thinner, so it takes more space.
Host: And then there is K. This one bothers me.
Host: My library uses 0.07, from a design book.
Host: Another well-known source gives 0.107, for the same kind of drum.
Host: With that number, the drum is only 16.6 centimetres wide.
Host: Same equation, same gas, and a different drum.
Host: And without a mesh pad at the top, that source says: take half of K.
Host: So write down where your K comes from. It is an input, not a fact.

## Now ask the liquid
Short: The check that my code leaves out | Five minutes of liquid need a drum 45 cm wide, not 21. | Giữ lỏng 5 phút cần bình rộng 45 cm, không phải 21 cm.
[output drum_demo.expected 10-11 hl 10-10 | drum_demo.py: the liquid in the same drum]
Host: So far, every step was about the gas.
Host: But the drum has a second job. It holds the liquid.
Host: In this example, about half a litre of liquid leaves every second.
Host: The whole drum has 27 litres. Divide the two: 58 seconds.
Host: Imagine that the pump at the bottom stops.
Host: Even an empty drum is full in less than a minute.
Host: That is not much time for a valve, and none for a person.
[chart Width of the drum, in cm | For the gas = 20.6 (21) | For 5 minutes of liquid = 45 (45) | source drum_demo.expected]
Host: A common rule of thumb asks for about 5 minutes of liquid.
Host: The idea is simple. Valves and people need time to react.
Host: You can argue about the 5. Take one minute, if you like.
Host: One minute of liquid does not fit in this drum either.
Host: Let's give the liquid the lower half of the drum.
Host: Then we need 284 litres. That is 10 times more.
Host: The drum is now 45 centimetres wide, and 1.8 metres high.
Host: Could you keep the narrow drum, and only make it taller?
Host: Then the liquid alone is a column of 4.3 metres.
Host: That is a pipe, not a drum.
Host: So in this example, the liquid sets the size, not the gas.
Host: The bigger need wins. My code knows only one of the two.

## What I take from this
Short: A right answer to half of the question | The tests were green, because they checked the equation and not the drum. | Test xanh vì chỉ kiểm công thức, không kiểm cái bình.
[points My view | Green tests check the code, not the question | Write the missing check into the notes | Ask: what else can set the size? | source my own view]
Host: Here is what I take from this.
Host: Nothing in my code was wrong. The tests were green.
Host: And the result file was valid. Valid means: the form is right.
Host: It does not mean that the drum is big enough.
Host: All of them test the equation. None of them tests the question.
Host: A right answer to half of the question can still hurt you.
Host: I did one thing well. The notes in the code say it openly.
Host: They say: the liquid hold-up is not checked.
Host: But a note does not stop anybody. A second number next to it might.
Host: So I would print both: the width for the gas, and for the liquid.
[points The limits | Ideal gas, so be careful at high pressure | No heads, no nozzles, no wall thickness | A study project, not a design tool | source flash-drum.md]
Host: And there are more limits. The gas is an ideal gas.
Host: There are no heads, no nozzles, and no wall thickness.
Host: This is a study project. Please don't build a vessel with it.

## Try it yourself
[points One question for you | Gas: 21 cm | Liquid: 45 cm | Which drum do you take?]
Host: You can run this in a minute. It is plain Python.
Host: Put in your own gas, your own liquid, and your own K.
Host: And look at both numbers before you pick the drum.
Host: The code, the hand calculation and the fact check are linked below.
Host: This is my own voice, cloned by a local AI model.
Host: Which check is missing in your own sizing sheet?
