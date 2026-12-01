def is_set(cards):
    if len(cards) != 3:
        return False

    color_check = ((cards[0].color + cards[1].color + cards[2].color) % 3 == 0)
    shape_check = ((cards[0].shape + cards[1].shape + cards[2].shape) % 3 == 0)
    count_check = ((cards[0].count + cards[1].count + cards[2].count) % 3 == 0)
    fill_check = ((cards[0].fill + cards[1].fill + cards[2].fill) % 3 == 0)

    return color_check and shape_check and count_check and fill_check

