from invoicing.totals import Line, invoice_total, line_total, subtotal, tax

ORDER = [
    Line("TENT-2P", 2, 189.00),
    Line("STAKE-10", 3, 12.49),
]


def test_line_total():
    assert line_total(Line("STAKE-10", 3, 12.49)) == 37.47


def test_subtotal():
    assert subtotal(ORDER) == 415.47


def test_tax_rounds_half_up():
    # $12.50 at 5% is $0.625 of tax: finance rounds that to $0.63.
    lines = [Line("MUG-ENAMEL", 1, 12.50)]
    assert tax(lines) == 0.63
    assert invoice_total(lines) == 13.13
