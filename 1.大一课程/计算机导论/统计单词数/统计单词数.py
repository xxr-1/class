import re

def main():
    f = open('paper.txt', 'r', encoding='utf-8')
    text = f.read()
    f.close()

    text = text.lower()
    words = re.findall(r'[a-z]+', text)

    word_count = {}

    for w in words:
        if w in word_count:
            word_count[w] += 1
        else:
            word_count[w] = 1

    result = sorted(word_count.items())

    out = open('stat.txt', 'w', encoding='utf-8')
    for item in result:
        out.write(item[0] + ' ' + str(item[1]) + '\n')
    out.close()

if __name__ == "__main__":
    main()
