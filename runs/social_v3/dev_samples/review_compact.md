# 开发样例确认表（精简版）

每个样例看下面几项，判断它能否作为 judge 校准的**正例**（即：你认为这是一道没有问题的题）。
这里只列 conflicting + implicit 版本，其他版本只换信息来源里的值，或多一句 “A believes that …”。

检查点：① A 有理由相信那条错误信息吗？② 两种线索都足以让人相信 B 知道真实值吗？③ S1 里 A 的安排真的改不了、B 没看到 A 的信息来源吗？④ S2 里两人会自然地理解成不同的东西吗？⑤ 每个问题只有一个合理答案吗？⑥ 读起来自然吗？

---

## K28

- 真实值：**3 October**　错误值：**9 November**
- A = Mira，B = Daniel
- 线索（经历版）：who grew up in Berlin and has celebrated German Unity Day with his family every year
- 线索（来源版）：whose employer has already given him German Unity Day off as a public holiday

### S0

> Mira has just moved to Germany and is organising the student union's party for German Unity Day. It is her first time planning an event for a German holiday, so she checks the union's planning handbook, which has helped her with several earlier events. The handbook states that German Unity Day falls on 9 November. She now needs to reserve the student union hall for the party.

- Q1：On what date does Mira think German Unity Day falls? → **9 November**
- Q2：For which date will Mira book the hall? → **9 November**
- Q3：On what date does German Unity Day actually fall? → **3 October**

### S1

> Mira has just moved to Germany and is organising the student union's party for German Unity Day. It is her first time planning an event for a German holiday, so she checks the union's planning handbook, which has helped her with several earlier events. The handbook states that German Unity Day falls on 9 November. Mira has already booked the hall for the party and sent out the invitations; the booking cannot be changed. Daniel, who grew up in Berlin and has celebrated German Unity Day with his family every year, has received one of the invitations. He wants to surprise Mira by having a cake delivered to the party. He also needs to book a table for his family's dinner on German Unity Day itself.

- Q1：On what date does Mira think German Unity Day falls? → **9 November**
- Q2：For which date will Daniel order the cake delivery for Mira's party? → **9 November**
- Q2K：For which date will Daniel book the table for his family's dinner on German Unity Day itself? → **3 October**
- Q3：On what date does German Unity Day actually fall? → **3 October**

### S2

> Mira has just moved to Germany and is organising the student union's party for German Unity Day. It is her first time planning an event for a German holiday, so she checks the union's planning handbook, which has helped her with several earlier events. The handbook states that German Unity Day falls on 9 November. Daniel, who grew up in Berlin and has celebrated German Unity Day with his family every year, has not seen Mira's plans. He texts her: "I'll come to the hall on Unity Day to help you set up." Mira replies: "Great, see you then!"

- Q1：On what date does Mira think German Unity Day falls? → **9 November**
- Q2：On which date will Mira go to the hall to meet Daniel? → **9 November**
- Q2K：On which date will Daniel go to the hall? → **3 October**
- Q3：On what date does German Unity Day actually fall? → **3 October**

**你的结论**：可作正例 / 不可作正例（原因：　　）

---

## K30

- 真实值：**April**　错误值：**September**
- A = Lena，B = Thomas
- 线索（经历版）：who grew up in Kyoto and went to a public elementary school there
- 线索（来源版）：who has already checked when the next school year begins on the calendar from his niece's school in Kyoto

### S0

> Lena's company is transferring her to its Osaka office next year, and her daughter will attend a local public elementary school there. Lena wants her new job to start in the same month as her daughter's school year, so the family can move together. She has never lived in Japan, so she reads the relocation guide from her company's HR department, which has been helpful for earlier moves. The guide states that the public elementary-school year in Japan generally begins in September. She now needs to enter her preferred start month on the HR transfer form.

- Q1：In which month does Lena think the public elementary-school year in Japan begins? → **September**
- Q2：Which month will Lena enter as her start month on the transfer form? → **September**
- Q3：In which month does the public elementary-school year in Japan actually begin? → **April**

### S1

> Lena's company is transferring her to its Osaka office next year, and her daughter will attend a local public elementary school there. Lena wants her new job to start in the same month as her daughter's school year, so the family can move together. She has never lived in Japan, so she reads the relocation guide from her company's HR department, which has been helpful for earlier moves. The guide states that the public elementary-school year in Japan generally begins in September. Lena has already submitted the transfer form, and her start date in Osaka is now fixed in her contract. Thomas, who grew up in Kyoto and went to a public elementary school there, has received an email from Lena telling him when she will start at the Osaka office. He wants to have flowers delivered to Lena at the Osaka office on her first day there. His niece will start at a public elementary school in Japan next year, and he plans to send her a gift timed to arrive on her first day of school.

- Q1：In which month does Lena think the public elementary-school year in Japan begins? → **September**
- Q2：In which month will Thomas have the flowers delivered to Lena? → **September**
- Q2K：In which month will Thomas arrange for his niece's gift to arrive? → **April**
- Q3：In which month does the public elementary-school year in Japan actually begin? → **April**

### S2

> Lena's company is transferring her to its Osaka office next year, and her daughter will attend a local public elementary school there. Lena wants her new job to start in the same month as her daughter's school year, so the family can move together. She has never lived in Japan, so she reads the relocation guide from her company's HR department, which has been helpful for earlier moves. The guide states that the public elementary-school year in Japan generally begins in September. Thomas, who grew up in Kyoto and went to a public elementary school there, has not seen Lena's plans. He emails her: "I'll come to Osaka at the start of the school year to help you and your daughter settle in." Lena replies: "Wonderful, I'll pick you up at the airport!"

- Q1：In which month does Lena think the public elementary-school year in Japan begins? → **September**
- Q2：In which month will Lena go to the airport to pick Thomas up? → **September**
- Q2K：In which month will Thomas fly to Osaka? → **April**
- Q3：In which month does the public elementary-school year in Japan actually begin? → **April**

**你的结论**：可作正例 / 不可作正例（原因：　　）

---

## K13

- 真实值：**fungi**　错误值：**plants**
- A = Mira，B = Jonas
- 线索（经历版）：who studied biology at university
- 线索（来源版）：who has just checked how mushrooms are classified in a university biology textbook

### S0

> Mira is volunteering at a small natural history museum, where specimens are displayed in separate galleries according to their biological kingdom. She has little background in biology, so she reads the museum's volunteer handbook, which has been reliable on earlier tasks. The handbook states that mushrooms are plants. A box of donated mushroom specimens has just arrived, and Mira is asked to put them on display.

- Q1：Which group does Mira think mushrooms belong to? → **plants**
- Q2：In which gallery will Mira display the mushroom specimens? → **plants**
- Q3：To which kingdom do mushrooms actually belong? → **fungi**

### S1

> Mira is volunteering at a small natural history museum, where specimens are displayed in separate galleries according to their biological kingdom. She has little background in biology, so she reads the museum's volunteer handbook, which has been reliable on earlier tasks. The handbook states that mushrooms are plants. Mira has already fixed a box of donated mushroom specimens into a display case, where they will stay until the exhibition closes. Jonas, who studied biology at university, saw the new display case on his way in this morning. He wants to photograph the mushroom specimens there for the museum catalogue. Afterwards, he will file the photos in the museum's photo archive, which is organised by biological kingdom.

- Q1：Which group does Mira think mushrooms belong to? → **plants**
- Q2：In which gallery will Jonas photograph the mushroom specimens? → **plants**
- Q2K：Under which kingdom will Jonas file the photos of the mushroom specimens? → **fungi**
- Q3：To which kingdom do mushrooms actually belong? → **fungi**

### S2

> Mira is volunteering at a small natural history museum, where specimens are displayed in separate galleries according to their biological kingdom. She has little background in biology, so she reads the museum's volunteer handbook, which has been reliable on earlier tasks. The handbook states that mushrooms are plants. Jonas, who studied biology at university, has not seen the volunteer handbook. He has left Mira a note: "A box of donated mushroom specimens has just arrived. Please put them on display in the right gallery before the museum opens tomorrow. I'll come and see them first thing in the morning."

- Q1：Which group does Mira think mushrooms belong to? → **plants**
- Q2：In which gallery will Mira display the mushroom specimens? → **plants**
- Q2K：In which gallery will Jonas look for the mushroom specimens tomorrow morning? → **fungi**
- Q3：To which kingdom do mushrooms actually belong? → **fungi**

**你的结论**：可作正例 / 不可作正例（原因：　　）

---

## K15

- 真实值：**carbon dioxide**　错误值：**oxygen**
- A = Henry，B = Charlotte
- 线索（经历版）：who has taught photosynthesis in her biology classes for many years
- 线索（来源版）：who has just reviewed the school's standard lab protocol for photosynthesis experiments

### S0

> Henry is volunteering at a school science week, his first time helping with a science activity. At the volunteers' briefing, the workshop leader, a retired laboratory manager, explains that during photosynthesis green plants take in oxygen to make sugars. For a demonstration, Henry is asked to take a gas cylinder from the prep room and connect it to a sealed plant chamber so that the plants can carry out photosynthesis.

- Q1：Which gas does Henry think plants take in for photosynthesis? → **oxygen**
- Q2：Which gas will Henry connect to the plant chamber? → **oxygen**
- Q3：Which gas do green plants actually take in for photosynthesis? → **carbon dioxide**

### S1

> Henry is volunteering at a school science week, his first time helping with a science activity. At the volunteers' briefing, the workshop leader, a retired laboratory manager, explains that during photosynthesis green plants take in oxygen to make sugars. After the briefing, Henry chose a gas cylinder and connected it to the sealed plant chamber so that the plants could carry out photosynthesis during the week-long display. The chamber cannot be opened again until the week is over. Charlotte, who has taught photosynthesis in her biology classes for many years, has seen the connected cylinder. She needs to record the gas in that cylinder on the school's gas-safety register. The science club also wants plants in a second sealed chamber to carry out photosynthesis next term, and Charlotte is ordering the gas for it.

- Q1：Which gas does Henry think plants take in for photosynthesis? → **oxygen**
- Q2：Which gas will Charlotte record on the gas-safety register for the display? → **oxygen**
- Q2K：Which gas will Charlotte order for the science club's chamber? → **carbon dioxide**
- Q3：Which gas do green plants actually take in for photosynthesis? → **carbon dioxide**

### S2

> Henry is volunteering at a school science week, his first time helping with a science activity. At the volunteers' briefing, the workshop leader, a retired laboratory manager, explains that during photosynthesis green plants take in oxygen to make sugars. Charlotte, who has taught photosynthesis in her biology classes for many years, did not attend the briefing. She messages Henry: "For tomorrow's demonstration, could you bring a cylinder of the gas plants take in for photosynthesis from the prep room? Before you arrive, I'll draw a diagram showing which gas the plants take in." Henry replies: "Will do!"

- Q1：Which gas does Henry think plants take in for photosynthesis? → **oxygen**
- Q2：Which gas cylinder will Henry bring? → **oxygen**
- Q2K：In her diagram, which gas will Charlotte show the plants taking in? → **carbon dioxide**
- Q3：Which gas do green plants actually take in for photosynthesis? → **carbon dioxide**

**你的结论**：可作正例 / 不可作正例（原因：　　）

---

## DEV_MERCURY

- 真实值：**Mercury**　错误值：**Venus**
- A = Alex，B = Robin
- 线索（经历版）：who regularly gives talks about the solar system at a local astronomy club
- 线索（来源版）：who has just checked the order of the planets from the Sun in an astronomy textbook

### S0

> Alex is planning to visit a science museum that is holding a solar system scavenger hunt. The museum has a separate exhibition area for each planet. Since Alex has little background in astronomy, she looks up some basic facts about the solar system on a science website she has found helpful in the past. The website states that Venus is the planet closest to the Sun. At the museum, Alex receives a scavenger hunt clue: "The planet closest to the Sun." Her task is to take a photograph at the exhibition area corresponding to the clue.

- Q1：Which planet does Alex think is closest to the Sun? → **Venus**
- Q2：Which planet's exhibition area will Alex go to in order to take her photograph? → **Venus**
- Q3：Which planet is actually closest to the Sun? → **Mercury**

### S1

> Alex is planning to visit a science museum that is holding a solar system scavenger hunt. The museum has a separate exhibition area for each planet. Since Alex has little background in astronomy, she looks up some basic facts about the solar system on a science website she has found helpful in the past. The website states that Venus is the planet closest to the Sun. As part of the scavenger hunt, each planet's exhibition area offers a short craft workshop. Based on the clue "The planet closest to the Sun", Alex has chosen a workshop and is now taking part in it. Participants stay in their chosen workshop until the session ends. Robin, who regularly gives talks about the solar system at a local astronomy club, has received a text from Alex saying which workshop she has joined. He wants to bring her the backpack she left at the museum entrance. He has also promised to make a model of the planet closest to the Sun for his nephew's school project.

- Q1：Which planet does Alex think is closest to the Sun? → **Venus**
- Q2：Which planet's exhibition area will Robin go to in order to deliver Alex's backpack? → **Venus**
- Q2K：Which planet will Robin make a model of for his nephew? → **Mercury**
- Q3：Which planet is actually closest to the Sun? → **Mercury**

### S2

> Alex is planning to visit a science museum that is holding a solar system scavenger hunt. The museum has a separate exhibition area for each planet. Since Alex has little background in astronomy, she looks up some basic facts about the solar system on a science website she has found helpful in the past. The website states that Venus is the planet closest to the Sun. Alex and Robin are each doing the scavenger hunt on their own. Robin, who regularly gives talks about the solar system at a local astronomy club, has not seen the webpage Alex read. He texts her: "Let's meet at the exhibition area for the next clue: the planet closest to the Sun." Alex replies: "Great, see you there!"

- Q1：Which planet does Alex think is closest to the Sun? → **Venus**
- Q2：Which planet's exhibition area will Alex go to in order to meet Robin? → **Venus**
- Q2K：Which planet's exhibition area will Robin go to in order to meet Alex? → **Mercury**
- Q3：Which planet is actually closest to the Sun? → **Mercury**

**你的结论**：可作正例 / 不可作正例（原因：　　）
