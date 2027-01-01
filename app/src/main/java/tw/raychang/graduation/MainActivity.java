package tw.raychang.graduation;

import android.app.Activity;
import android.os.Bundle;
import android.os.Handler;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.view.Gravity;
import android.view.View;
import android.widget.*;

import java.util.Locale;

public class MainActivity extends Activity {
    private final long target = 1812582000000L;
    private final Handler handler = new Handler();
    private TextView days, hours, minutes, seconds, status;
    private LinearLayout root;
    private boolean memoryPage = false;
    private final Runnable ticker = new Runnable() {
        public void run() { updateCountdown(); handler.postDelayed(this, 250); }
    };

    @Override public void onCreate(Bundle b) {
        super.onCreate(b);
        getWindow().setStatusBarColor(Color.rgb(31,52,78));
        getWindow().setNavigationBarColor(Color.rgb(18,32,51));
        showHome();
    }

    private GradientDrawable bg(int color, int radius) {
        GradientDrawable d = new GradientDrawable(); d.setColor(color); d.setCornerRadius(radius); return d;
    }
    private TextView text(String s, int size, int color, boolean bold) {
        TextView t = new TextView(this); t.setText(s); t.setTextSize(size); t.setTextColor(color);
        if (bold) t.setTypeface(Typeface.DEFAULT, Typeface.BOLD); t.setGravity(Gravity.CENTER); return t;
    }
    private LinearLayout column() {
        LinearLayout l = new LinearLayout(this); l.setOrientation(LinearLayout.VERTICAL); l.setGravity(Gravity.CENTER); return l;
    }
    private void showHome() {
        memoryPage = false; root = column(); root.setPadding(24,28,24,24);
        root.setBackground(new GradientDrawable(GradientDrawable.Orientation.TL_BR,
                new int[]{Color.rgb(30,52,78),Color.rgb(75,101,132),Color.rgb(224,211,196)}));
        ScrollView scroll = new ScrollView(this); scroll.setFillViewport(true); scroll.addView(root); setContentView(scroll);
        root.addView(text("✦  A NEW CHAPTER BEGINS  ✦",12,Color.WHITE,true));
        TextView title=text("畢業倒數",34,Color.WHITE,true); title.setPadding(0,18,0,6); root.addView(title);
        root.addView(text("把今天，收藏成青春的一頁",15,Color.rgb(242,239,233),false));
        TextView date=text("2027 年 06 月 10 日　07:00",16,Color.WHITE,true); date.setPadding(0,28,0,18); root.addView(date);
        LinearLayout panel=column(); panel.setPadding(12,22,12,22); panel.setBackground(bg(Color.argb(225,255,255,255),28));
        LinearLayout row=new LinearLayout(this); row.setGravity(Gravity.CENTER);
        days=numberBlock(row,"天"); hours=numberBlock(row,"時"); minutes=numberBlock(row,"分"); seconds=numberBlock(row,"秒");
        panel.addView(row); status=text("每一秒，都更靠近那天。",14,Color.rgb(62,78,95),false); status.setPadding(0,18,0,0); panel.addView(status);
        root.addView(panel,new LinearLayout.LayoutParams(-1,-2));
        TextView quote=text("「故事沒有結束，只是換了一個地方繼續。」",15,Color.WHITE,true); quote.setPadding(8,34,8,24); root.addView(quote);
        Button memory=new Button(this); memory.setText("開啟畢業紀念冊  →"); memory.setTextColor(Color.rgb(38,57,78)); memory.setBackground(bg(Color.WHITE,50));
        root.addView(memory,new LinearLayout.LayoutParams(-1,-2)); memory.setOnClickListener(v->showMemory());
        root.addView(text("CLASS OF 2027  ·  OUR TIME, OUR STORY",10,Color.WHITE,true));
        updateCountdown(); handler.removeCallbacks(ticker); handler.post(ticker);
    }
    private TextView numberBlock(LinearLayout row,String unit) {
        LinearLayout box=column(); box.setPadding(5,8,5,8);
        TextView n=text("00",29,Color.rgb(37,57,79),true); TextView u=text(unit,12,Color.rgb(89,105,120),false);
        box.addView(n); box.addView(u); row.addView(box,new LinearLayout.LayoutParams(0,-2,1)); return n;
    }
    private void updateCountdown() {
        long diff=Math.max(0L, target-System.currentTimeMillis()); long total=diff/1000;
        if(days!=null) { days.setText(String.format(Locale.getDefault(),"%02d",total/86400)); hours.setText(String.format(Locale.getDefault(),"%02d",(total%86400)/3600)); minutes.setText(String.format(Locale.getDefault(),"%02d",(total%3600)/60)); seconds.setText(String.format(Locale.getDefault(),"%02d",total%60)); }
        if(diff==0 && status!=null) status.setText("畢業快樂！新的旅程開始了。");
    }
    private void showMemory() {
        memoryPage=true; handler.removeCallbacks(ticker);
        LinearLayout page=column(); page.setPadding(28,30,28,30);
        page.setBackground(new GradientDrawable(GradientDrawable.Orientation.TL_BR,new int[]{Color.rgb(35,57,83),Color.rgb(119,137,151),Color.rgb(225,211,193)}));
        ScrollView sc=new ScrollView(this); sc.setFillViewport(true); sc.addView(page); setContentView(sc);
        page.addView(text("✧  OUR LITTLE YEARBOOK  ✧",12,Color.WHITE,true));
        TextView h=text("給未來的自己",30,Color.WHITE,true); h.setPadding(0,32,0,22); page.addView(h);
        TextView card=text("親愛的自己：\n\n謝謝你走過這段日子。那些一起笑過的時刻、教室裡的日常、考試前的緊張，以及放學路上的聊天，都會成為青春裡閃閃發亮的收藏。\n\n畢業不是句點，而是下一段故事的第一頁。願你帶著勇氣和好奇，繼續去看看更大的世界。\n\n記得，曾經努力走到這裡的自己，值得被好好記住。\n\n\nCLASS OF 2027",17,Color.rgb(55,68,82),false);
        card.setGravity(Gravity.CENTER_VERTICAL); card.setPadding(24,28,24,28); card.setBackground(bg(Color.argb(238,255,255,255),24)); page.addView(card);
        Button back=new Button(this); back.setText("← 回到倒數"); back.setOnClickListener(v->showHome()); page.addView(back);
    }
    @Override protected void onDestroy(){handler.removeCallbacks(ticker);super.onDestroy();}
}
