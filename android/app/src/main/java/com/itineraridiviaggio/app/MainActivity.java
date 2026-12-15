package com.itineraridiviaggio.app;

import android.graphics.Color;
import android.os.Bundle;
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
    }
}
