# created via agents

def subtract(a, b):
    """Return a - b"""
    return a - b

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Subtract two numbers")
    parser.add_argument("a", type=float, help="Minuend")
    parser.add_argument("b", type=float, help="Subtrahend")
    args = parser.parse_args()
    result = subtract(args.a, args.b)
    if isinstance(result, float) and result.is_integer():
        print(int(result))
    else:
        print(result)
