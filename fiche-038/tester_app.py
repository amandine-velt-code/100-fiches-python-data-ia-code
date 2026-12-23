from streamlit.testing.v1 import AppTest

# lance app.py sans navigateur
at = AppTest.from_file("app.py").run(timeout=10)
assert not at.exception
for m in at.metric:
    print(m.label, "=", m.value, "|", m.delta)
# choisit « Plantes », puis relance (= un clic)
at.sidebar.multiselect[0].select("Plantes").run()
print(at.caption[0].value)
print(at.metric[1].label, "=", at.metric[1].value)
