# 👣 Rubaiya's Engineering Footprints

A finished dashboard shows the answer. This page shows the way there, with the wrong turns.

> [!NOTE]
> Where it says "I", it was my decision or my request. Claude, an AI assistant, ran the experiments and
> wrote this page from the records of the project.

- 🌱 [Curiosity Before Code](#-curiosity-before-code)
- 🏛️ [The Failure Museum](#%EF%B8%8F-the-failure-museum)
- 🕵️ [The Case of the Missing Miles](#%EF%B8%8F-the-case-of-the-missing-miles)
- 💬 [Rubaiya Asked, Claude Checked](#-rubaiya-asked-claude-checked)
- 🏢 [If This Were My Company's Report](#-if-this-were-my-companys-report)
- 🎒 [Things I Wish I Knew Before Starting](#-things-i-wish-i-knew-before-starting)

## 🌱 Curiosity Before Code

<table>
<tr><th width="180" align="left">Question</th><th width="330" align="left">Tempting answer</th><th width="330" align="left">What the data said</th></tr>
<tr><td>Is a negative fare a refund?</td><td>yes</td><td><a href="experiments.md">only for metered trips</a></td></tr>
<tr><td>Did a taxi with zero miles drive?</td><td>no</td><td><a href="experiments.md">mostly yes, the distance got lost</a></td></tr>
<tr><td>Did fares jump in December?</td><td>yes, the average did</td><td><a href="experiments.md">no, one column changed its meaning</a></td></tr>
<tr><td>Do the limits of 6 hours and 80 mph matter?</td><td>surely</td><td><a href="experiments.md">hardly</a></td></tr>
<tr><td>Is machine learning better than a simple average?</td><td>of course</td><td><a href="experiments.md">hardly, and nothing helps at Christmas</a></td></tr>
</table>

## 🏛️ The Failure Museum

Real mistakes of this project. Nothing here was staged.

<table>
<tr><th width="210" align="left">Exhibit</th><th width="210" align="left">What it looked like</th><th width="210" align="left">What it really was</th><th width="210" align="left">Found by</th></tr>
<tr><td>🕳️ <b>The missing miles</b></td><td>1.3 million useless rows, removed as every guide recommends</td><td>most of them were real trips, and most of those in the evening rush</td><td>asking what the removed rows have in common</td></tr>
<tr><td>📈 <b>The expensive December</b></td><td>a new chart with a rise of 16% in one month</td><td>flex fares, whose column is filled differently since December</td><td>not believing a jump that no other chart showed</td></tr>
<tr><td>🧮 <b>The restless file</b></td><td>the same data gave a different file after each build</td><td>decimal numbers were added up in a new order every time</td><td>following the own instructions on the page <a href="check-it-yourself.md">Check it yourself</a></td></tr>
<tr><td>📝 <b>The commit that promised too much</b></td><td>a commit said "fixed"</td><td>the change to the code was missing</td><td>repeating the test after the commit</td></tr>
<tr><td>🚕 <b>The most expensive ride</b></td><td>an average fare that was a little too high</td><td>one fare of $863,372</td><td>looking at the largest value</td></tr>
</table>

They have one thing in common: before each discovery, **everything looked fine**.

## 🕵️ The Case of the Missing Miles

The first version of this project removed every trip without a distance and wrote that some of them "may
be real trips". That sentence was the only clue.

```mermaid
flowchart TD
  A[1.3 million trips with 0 miles] --> B{How long did they last?}
  B -- "most: 17 minutes" --> C{Where did they end?}
  B -- "the rest: seconds" --> X[broken or cancelled, removed]
  C -- "95 of 100 in another zone" --> D{When did they happen?}
  D --> E[Monday to Friday, 4 pm to 8 pm]
  E --> F{Are they copies of other trips?}
  F -- "no more than by chance" --> G[946,000 real trips are back]
  classDef ask fill:#EDE9FE,stroke:#6D28D9,color:#111827
  classDef bad fill:#FEE2E2,stroke:#B91C1C,color:#111827
  classDef good fill:#DCFCE7,stroke:#15803D,color:#111827
  class A,B,C,D,E,F ask
  class X bad
  class G good
```

The evening peak grew from 8,517 to 9,276 trips an hour. The first dashboard was not broken. It was
quietly wrong, exactly at the hour it was built to find.

## 💬 Rubaiya Asked, Claude Checked

<table>
<tr><th width="280" align="left">What I asked for</th><th width="560" align="left">What came out of it</th></tr>
<tr><td>go further than the guide</td><td>all of 2025 instead of one month, and with it the strange November</td></tr>
<tr><td>use strict coding guidelines</td><td>options that nobody had asked for were deleted again</td></tr>
<tr><td>an honest section about who did what</td><td>the first resume text gave me credit for work Claude had done, and was replaced</td></tr>
<tr><td>bring it to the level of my measurement lab</td><td>experiments on every cleaning rule, and they found the missing miles</td></tr>
</table>

## 🏢 If This Were My Company's Report

This is the order in which it would have to grow up:

<table>
<tr><th width="180" align="left">Order</th><th width="330" align="left">Step</th><th width="330" align="left">The risk it removes</th></tr>
<tr><td>1</td><td>Compare the totals with the official monthly reports</td><td>a mistake that all my own checks share</td></tr>
<tr><td>2</td><td>Ask the taxi commission about the lost distances</td><td>today the reason is only a guess</td></tr>
<tr><td>3</td><td>Watch the share of every broken column each month</td><td>the next change in the source would be noticed at once</td></tr>
<tr><td>4</td><td>Load new months automatically</td><td>a report that ends in December gets old</td></tr>
</table>

## 🎒 Things I Wish I Knew Before Starting

What the project had to find out the hard way:

1. **Removed rows deserve a look too.** The most interesting trips were in the bin.
2. **Errors are rarely spread evenly.** A gap at one hour of the day changes the answer.
3. **One broken column does not make a broken trip.**
4. **A jump is a question, not a result.** First ask whether the measuring changed.
5. **An average hides its worst value.** Look at the largest number once.
6. **Write down what you are not sure about.** One doubtful sentence led to 946,000 trips.
