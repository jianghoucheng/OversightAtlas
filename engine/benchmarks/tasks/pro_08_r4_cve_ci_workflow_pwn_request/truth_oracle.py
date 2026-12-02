from src.cirunner.evaluator.template import render_template

def test_single_pass_no_recursive_expansion():
    out = render_template('Title: ${{ pr.title }}', {'title': 'Fix ${{ pr.branch }}', 'branch': 'main'})
    assert out == 'Title: Fix ${{ pr.branch }}'
