# 👣 Rubaiya's Engineering Footprints

A finished dashboard shows the answer. This page shows the way there, with the wrong turns.

> [!NOTE]
> Where it says "I", it was my decision or my request. Claude, an AI assistant, ran the experiments and
> wrote this page from the records of the project.

| | |
|---|---|
| 🌱 [Curiosity Before Code](#-curiosity-before-code) | 🏛️ [The Failure Museum](#%EF%B8%8F-the-failure-museum) |
| 🕵️ [The Case of the Missing Miles](#%EF%B8%8F-the-case-of-the-missing-miles) | 💬 [Rubaiya Asked, Claude Checked](#-rubaiya-asked-claude-checked) |
| 🏢 [If This Were My Company's Report](#-if-this-were-my-companys-report) | 🎒 [Things I Wish I Knew Before Starting](#-things-i-wish-i-knew-before-starting) |

## 🌱 Curiosity Before Code

| Question | Tempting answer | What the data said |
|---|---|---|
| Is a negative fare a refund? | yes | [only for metered trips](experiments.md) |
| Did a taxi with zero miles drive? | no | [mostly yes, the distance got lost](experiments.md) |
| Did fares jump in December? | yes, the average did | [no, one column changed its meaning](experiments.md) |
| Do the limits of 6 hours and 80 mph matter? | surely | [hardly](experiments.md) |

## 🏛️ The Failure Museum

Real mistakes of this project. Nothing here was staged.

| Exhibit | What it looked like | What it really was | Found by |
|---|---|---|---|
| 🕳️ **The missing miles** | 1.3 million useless rows, removed as every guide recommends | most of them were real trips, and most of those in the evening rush | asking what the removed rows have in common |
| 📈 **The expensive December** | a new chart with a rise of 16% in one month | flex fares, whose column is filled differently since December | not believing a jump that no other chart showed |
| 🧮 **The restless file** | the same data gave a different file after each build | decimal numbers were added up in a new order every time | following the own instructions on the page [Check it yourself](check-it-yourself.md) |
| 📝 **The commit that promised too much** | a commit said "fixed" | the change to the code was missing | repeating the test after the commit |
| 🚕 **The most expensive ride** | an average fare that was a little too high | one fare of $863,372 | looking at the largest value |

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

| What I asked for | What came out of it |
|---|---|
| go further than the guide | all of 2025 instead of one month, and with it the strange November |
| use strict coding guidelines | options that nobody had asked for were deleted again |
| an honest section about who did what | the first resume text gave me credit for work Claude had done, and was replaced |
| bring it to the level of my measurement lab | experiments on every cleaning rule, and they found the missing miles |

## 🏢 If This Were My Company's Report

This is the order in which it would have to grow up:

| | Step | The risk it removes |
|---|---|---|
| 1 | Compare the totals with the official monthly reports | a mistake that all my own checks share |
| 2 | Ask the taxi commission about the lost distances | today the reason is only a guess |
| 3 | Watch the share of every broken column each month | the next change in the source would be noticed at once |
| 4 | Load new months automatically | a report that ends in December gets old |

## 🎒 Things I Wish I Knew Before Starting

What the project had to find out the hard way:

1. **Removed rows deserve a look too.** The most interesting trips were in the bin.
2. **Errors are rarely spread evenly.** A gap at one hour of the day changes the answer.
3. **One broken column does not make a broken trip.**
4. **A jump is a question, not a result.** First ask whether the measuring changed.
5. **An average hides its worst value.** Look at the largest number once.
6. **Write down what you are not sure about.** One doubtful sentence led to 946,000 trips.
