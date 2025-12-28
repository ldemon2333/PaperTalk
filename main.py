from papertalk.cli import PaperTalkCLI


def main() -> None:
    cli = PaperTalkCLI()
    result = cli.run()
    if result:
        print(result)


if __name__ == "__main__":
    main()
