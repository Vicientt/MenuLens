# 01 — Users & Use Cases

## Target users (initial)

- college students
- young adults
- người mới tập gym (gym beginners)
- người đang cut / bulk / giữ dáng
- người hay ăn ngoài (frequent eat-out)
- người ăn nhiều ở local / Asian / ethnic restaurants
- người không muốn tự log calories từng gram

These users share one trait: they eat out often but don't want to manually log every
gram of food, yet still care about their fitness goal.

---

## Example user query

> "Tôi còn 900 calories hôm nay. Tôi muốn ăn Thai hoặc Vietnamese, muốn no, không muốn
> ăn salad, budget dưới $20. Tôi nên đi đâu và gọi món gì?"

MenuLens responds:

> "Nếu có quán phở, chọn **pho tai, less noodles, extra beef**. Estimate **700–950
> calories**. Nếu đi Thai, chọn **Tom Yum + Som Tam + half rice**. Tránh
> Pad Thai/Fried Rice hôm nay vì oil + noodle/rice + sauce làm calorie risk cao."

---

## Example recommendation output

**Input**

```text
Restaurant: Thai restaurant
Goal: cutting
Calories left: 900
Preference: filling, Asian food
Budget: $20
```

**Menu**

```text
Pad Thai
Tom Yum
Som Tam
Green Curry
Basil Chicken
Fried Rice
```

**Output**

```text
Best choice:
Tom Yum + Som Tam + half rice

Estimated:
550–800 calories

Why:
This is soup/salad-based, gives high volume, and has lower oil and carb risk
than fried noodles or fried rice.

Second choice:
Basil Chicken + half rice, sauce light

Estimated:
650–950 calories

Why:
Good protein, but rice portion and stir-fry oil can increase calories.

Avoid today:
Pad Thai and Fried Rice

Why:
Both are noodle/rice-heavy and often cooked with oil and sweet/salty sauces,
so they can easily pass 1000 calories.
```

This output combines three features: the **recommendation engine** (ranking), the
**calorie range estimator** (the numbers), and the **explanation generator** (the
natural language "Why").
