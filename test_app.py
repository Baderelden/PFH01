from io import BytesIO
from unittest.mock import patch
from PIL import Image
from streamlit.testing.v1 import AppTest
from imaging import Discussion


def sample(colour):
    f = BytesIO()
    Image.new("RGB", (240,240), colour).save(f, "PNG")
    return f.getvalue()


def shown(s):
    assert not app.exception
    return any(s in m.value for m in app.markdown)


with patch.dict("os.environ", OPENAI_API_KEY="dummy"), patch("imaging.discuss") as mock:
    mock.return_value = Discussion(priority="unknown", view="Test frame", observations="test",
                                  explanation="test", limitations="test", question="test")
    app = AppTest.from_file("streamlit_app.py").run()
    app.file_uploader[0].upload("test.png", sample("white"), "image/png").run()
    assert app.get("image") and app.button[-1].disabled
    app.checkbox[0].check().run()
    app.button[-1].click().run()
    assert shown("Test frame") and mock.call_count == 1
    app.file_uploader[0].clear().run()
    assert not shown("Test frame")
    app.file_uploader[0].upload("next.png", sample("grey"), "image/png").run()
    assert not shown("Test frame") and not app.checkbox[0].value
    app.button[0].click().run()
    assert not app.get("image")
    app.file_uploader[0].upload("broken.png", b"broken", "image/png").run()
    assert app.error
    app.radio[0].set_value("Worked examples").run()
    for i, colour in enumerate(["GREEN","YELLOW","RED"]):
        app.radio[1].set_value(app.radio[1].options[i]).run()
        assert shown(colour)
    assert mock.call_count == 1
    print("All checks passed.")
