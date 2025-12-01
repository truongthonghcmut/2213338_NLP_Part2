from nltk import load_parser

def main():
    input_path = "data/grammar.fcfg"
    output_path = "output/grammar.txt"
    try:
        parser = load_parser(input_path, trace=0)
        grammar = parser.grammar()
        rules = grammar.productions()
        with open(output_path, "w", encoding="utf-8") as f:
            for rule in rules:
                f.write(str(rule) + "\n")
        print(f"Grammar loaded successfully.")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()