from nltk import load_parser

def main():
    grammar_path = "data/grammar.fcfg"
    input_path = "input/sentences.txt"
    output_path = "output/parse-results.txt"

    try:
        parser = load_parser(grammar_path, trace=0)
        with open(input_path, "r", encoding="utf-8") as f:
            sentences = [line.strip() for line in f if line.strip()]
        results = []
        for idx, sentence in enumerate(sentences, start=1):
            words = sentence.split()
            try:
                trees = list(parser.parse(words))
                if trees:
                    tree_str = trees[0].pformat()
                    results.append(tree_str)
                    print(f"Parsed ({idx}/{len(sentences)}): {sentence}")
                else:
                    results.append("()")
                    print(f"Invalid ({idx}/{len(sentences)}): {sentence}")
            except Exception as e:
                results.append("()")
                print(f"Error ({idx}/{len(sentences)}): {e}")

        with open(output_path, "w", encoding="utf-8") as f:
            for tree_str in results:
                f.write(tree_str + "\n\n")

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()