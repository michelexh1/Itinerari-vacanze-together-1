package com.itineraridiviaggio.app;

import android.graphics.Color;
import android.os.Bundle;
import android.webkit.WebView;
import androidx.activity.OnBackPressedCallback;
import androidx.activity.EdgeToEdge;
import androidx.activity.SystemBarStyle;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        // icone chiare (ora, batteria) sopra il blu dell'app
        SystemBarStyle scuro = SystemBarStyle.dark(Color.TRANSPARENT);
        EdgeToEdge.enable(this, scuro, scuro);
        // tasto indietro: prima chiude la scheda o torna alla pagina di prima, poi esce dall'app
        getOnBackPressedDispatcher().addCallback(this, new OnBackPressedCallback(true) {
            @Override
            public void handleOnBackPressed() {
                WebView pagina = getBridge() == null ? null : getBridge().getWebView();
                if (pagina != null && pagina.canGoBack()) pagina.goBack();
                else moveTaskToBack(true);
            }
        });
    }
}
