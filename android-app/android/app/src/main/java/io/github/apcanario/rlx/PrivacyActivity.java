package io.github.apcanario.rlx;

import android.app.Activity;
import android.os.Bundle;

/**
 * Row 34: the privacy policy inside the app, as Google Play asks. It opens from a long press on the icon
 * (res/xml/shortcuts.xml), in a task of its own; back closes it. The words are string resources, in English
 * and Portuguese: nothing is loaded. The hub and the games stay without text and do not know this page.
 */
public class PrivacyActivity extends Activity {

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.privacy);
    }
}
