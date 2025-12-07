# 📦 Frame Home Exercise: Product Matching

## 🎯 Goal

[cite_start]Find a match for an Amazon product on Alibaba and provide a **confidence score** for the top result[cite: 3].

## 💡 Background

[cite_start]Dropshipping has become a major trend in e-commerce due to its low startup costs, ease of entry, and scalability[cite: 4]. [cite_start]Platforms like Amazon and global suppliers on AliExpress allow entrepreneurs to quickly launch online stores without managing inventory[cite: 5].

## 📝 Task

[cite_start]Generate a list of all Amazon products that have matching items on Alibaba, along with their matching partners[cite: 7].

1.  [cite_start]Write a Python script that enumerates all Amazon items from `"amazon_items.json"`[cite: 8].
2.  [cite_start]For each Amazon item, generate a **50 character maximum length string** and search it on Alibaba (Hint: extract the most significant terms of the Amazon product and use them)[cite: 9].
3.  [cite_start]Calculate a **confidence score** for each of the returned results[cite: 10].
4.  [cite_start]Decide on a **threshold** for "matching items"[cite: 11].
5.  [cite_start]Decide on a way to **show the results**[cite: 12].

## 🛠️ Resources

1.  [cite_start]**Python file:** `alibaba_search.py` function `"alibaba_get_search_result_titles"`[cite: 14].
    * [cite_start]**Input:** Search string[cite: 15].
    * [cite_start]**Output:** A dictionary with IDs and search result titles[cite: 16].
2.  [cite_start]**Amazon item list file:** `amazon_items.json`[cite: 17].

## 🧭 General Guidelines

* [cite_start]Please invest **up to 3 hours** in this task; there's no need to provide a complete solution[cite: 20].
* Please focus on **text-based methods**. [cite_start]You are not required to expand to additional domains (e.g., image recognition)[cite: 21, 22].
* [cite_start]Keep in mind that the existence of a matching product on Alibaba is not guaranteed[cite: 23].

## 🧑‍🤝‍🧑 Next Meeting Discussion

[cite_start]We would like you to walk us through your thought process and discuss[cite: 25]:

* [cite_start]Possible architectures for handling such a task on a large scale[cite: 26].
* [cite_start]Ideas you did not pursue due to time constraints[cite: 27].

## 📤 Outputs

Please submit the following:

* [cite_start]Solution source code (could be a partial solution)[cite: 29].
* [cite_start]`Readme.md` explaining your code, thought process, and future things you would have liked to do (given more time...)[cite: 30, 31].
* [cite_start]A list of reading materials you used[cite: 32].

[cite_start]Feel free to contact us on any question[cite: 33].