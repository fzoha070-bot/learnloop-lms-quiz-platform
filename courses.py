"""Each question contains a prompt, four options, a zero-based key and feedback."""
samples=[
('Python foundations','Use lists, conditions and loops to calculate an order total.',[
('Lists and indexes',"""A list stores values in order. The first position is 0, so prices[1] reads the second price. len(prices) counts items. append adds one item at the end.

prices = [100, 40, 20]
prices.append(10)
print(prices[1], len(prices))

Try it in Python. The two values printed are 40 and 4. Change the index to -1 to read the last price."""),
('Filtering with a loop',"""A for loop visits each item. Indentation groups the instructions inside a loop or condition. Use >= to include the threshold and == to compare values.

total = 0
for price in [100, 40, 20]:
    if price >= 40:
        total += price
print(total)

Trace the loop. The running total goes from 0 to 100 to 140. The last price is skipped. Change >= to > and check which price drops out.""")],[
('What does [100, 40, 20][1] return?',['100','40','20','1'],1,'List positions start at zero. Index 1 is the second item.'),
('Which expression counts the prices?',['prices.count()','size(prices)','len(prices)','prices.length'],2,'len returns the number of items in a Python list.'),
('How do you add 10 at the end of prices?',['prices.append(10)','prices.push(10)','add prices 10','prices + 10'],0,'append adds one element to an existing list.'),
('Which test includes a price of exactly 40 and all larger prices?',['price > 40','price == 40','price < 40','price >= 40'],3,'Greater than or equal to includes the threshold.'),
('Add only prices greater than 40 from [100, 40, 20]. What is the total?',['160','100','140','60'],1,'Only 100 is strictly greater than 40.')]),
('SQL for inventory','Query a small stock table and identify items to reorder.',[
('Select rows',"""Imagine an items table with columns id, name and qty. It contains Cable (8), Mouse (3) and Hub (0). The primary key id identifies each row uniquely.

SELECT name, qty FROM items
WHERE qty <= 3
ORDER BY qty ASC;

SELECT picks columns. WHERE filters rows. ASC sorts from low to high. This query lists Hub first, then Mouse."""),
('Summarise stock',"""COUNT(*) counts rows. SUM(qty) adds quantities. AVG(qty) calculates their mean.

SELECT COUNT(*), SUM(qty) FROM items;

For the three items the result is 3 and 11. A WHERE clause before aggregation can restrict the rows. With WHERE qty > 0, the count becomes 2 and the sum stays 11.""")],[
('Which clause filters individual rows?',['WHERE','FROM','ORDER BY','SELECT'],0,'WHERE removes rows that fail its condition.'),
('Which product comes first when sorting 8 cables, 3 mice and 0 hubs by qty ASC?',['Cable','Mouse','Hub','No rows'],2,'Ascending order starts with the smallest number.'),
('Which expression counts all rows?',['SUM(qty)','COUNT(*)','AVG(qty)','MAX(qty)'],1,'COUNT(*) includes rows with zero quantities.'),
('What is SUM(qty) for quantities 8, 3 and 0?',['3','8','0','11'],3,'SUM adds the values: 8 + 3 + 0 = 11.'),
('What is the purpose of a primary key?',['Identify each row uniquely','Sort by price','Add quantities','Rename a table'],0,'A primary key distinguishes one record from another.')]),
('Web development','Connect HTML forms, CSS styling and JavaScript events to a Flask route.',[
('Structure and style',"""HTML describes content. A label tells users what an input expects. A matching for and id pair connects them. The name attribute determines the key submitted to the server.

<label for="city">City</label>
<input id="city" name="location" class="field">

CSS uses .field to match that class and #city to match that ID. Try setting .field { padding: 10px; } to add space inside the input."""),
('Events and requests',"""JavaScript can respond to a change without reloading the page. The input event fires as the user edits a field.

const box = document.querySelector('#city')
box.addEventListener('input', () => console.log(box.value))

A form with method="post" sends values to its action URL. For a normal form submission Flask reads the location field using request.form.get('location'). Validate the submitted data on the server because browser checks can be skipped.""")],[
('Which language describes the structure of a web page?',['SQL','CSS','HTML','Python'],2,'HTML defines elements such as headings, labels and forms.'),
('Which CSS selector targets class field?',['.field','#field','field()','@field'],0,'A dot selects a class. A hash selects an ID.'),
('What connects a label to its input?',['A matching color','Matching for and id','A shared placeholder','Equal widths'],1,'The label for attribute references the input ID.'),
('Which event fires as text is edited?',['load','scroll','resize','input'],3,'The input event tracks changes while typing.'),
('An input has id city and name location. Which Flask key reads its submitted value?',['city','location','field','input'],1,'The name attribute becomes the form key.')])]

