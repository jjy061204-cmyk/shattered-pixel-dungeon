/*
 * Shattered Pixel Dungeon 모드: 도박사 전용 상점 — 플래티넘 라운지 '래빗 홀' (플래티넘 칩으로만 삼)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.windows;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.HighRollerSlots;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.platinum.*;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.HeroSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.ui.Button;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.input.PointerEvent;
import com.watabou.noosa.BitmapText;
import com.watabou.noosa.Game;
import com.watabou.noosa.Gizmo;
import com.watabou.noosa.Image;
import com.watabou.noosa.NinePatch;
import com.watabou.noosa.PointerArea;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Random;
import com.watabou.utils.Reflection;

import java.util.ArrayList;

//플래티넘 라운지 '래빗 홀' (12-20 저녁 4판): 원작 녹픽던 창 문법(귀퉁이 징 박힌 판·안으로 파인 칸·꺾인 탭·빛 받은 단추)을
//라운지 빛깔로. 위(가로 화면은 왼쪽)에 라운지 벽 앞의 주인·말풍선·가진 칩, 판에 붙은 분류 탭, 안쪽 판의 물건 칸(그림·값 띠·보유),
//아래(가로 화면은 왼쪽 아래)에 고른 물건의 정보와 [사기]. 창을 다시 열지 않고 그 자리에서 바뀜
public class WndPlatinumShop extends Window {

	//platinum_shop.png 좌표 (tools/art-src/platinum/shop_ui2.py)
	private static final int[] PANEL = { 0, 0, 24, 24, 7, 7, 7, 7 };
	private static final int[] SLOT = { 24, 0, 20, 20, 4, 4, 4, 4 };
	private static final int[] SLOT_SEL = { 44, 0, 20, 20, 5, 5, 5, 5 };
	private static final int[] TAB = { 64, 0, 12, 16, 3, 4, 3, 2 };
	private static final int[] TAB_SEL = { 76, 0, 12, 18, 3, 4, 3, 3 };
	private static final int[] BTN = { 88, 0, 16, 14, 4, 4, 4, 4 };
	private static final int[] BTN_DOWN = { 104, 0, 16, 14, 4, 4, 4, 4 };
	private static final int[] BTN_OFF = { 120, 0, 16, 14, 4, 4, 4, 4 };
	private static final int[] PILL = { 136, 0, 14, 11, 4, 4, 4, 4 };
	private static final int[] INSET = { 150, 0, 14, 14, 4, 4, 4, 4 };
	private static final int[] GRID = { 184, 0, 24, 24, 6, 6, 6, 6 };
	private static final int[] DIV = { 208, 0, 24, 3, 4, 0, 4, 0 };
	private static final int[] SOLD = { 208, 4, 14, 9, 4, 4, 4, 4 };
	private static final int[] PRICE = { 232, 0, 12, 9, 4, 4, 4, 4 };
	private static final int[] HAVE = { 232, 10, 10, 7, 3, 3, 3, 3 };

	private static final int BODY_W = 128;
	private static final int CARD_W = 28, CARD_H = 30, CARD_GAP_Y = 2;
	private static final int GOLD = 0xFFD860, CREAM = 0xF4E8D8, DIM = 0xA8949E, RED = 0xFF6A6A, CHIPC = 0xE8F0FF;

	//구매 제한: 층마다 / 구역(5층)마다 몇 개, 지닐 수 있는 수
	public enum Limit { NONE, FLOOR, REGION }

	public static class Entry {
		public final Class<? extends Item> cls;
		public final int price;
		public final Cat cat;
		public Limit limit = Limit.NONE;
		public int perPeriod = 0, maxHeld = 0;
		Entry( Cat cat, Class<? extends Item> cls, int price ){ this.cat = cat; this.cls = cls; this.price = price; }
		Entry limit( Limit l, int per, int held ){ limit = l; perPeriod = per; maxHeld = held; return this; }

		String periodKey(){
			if (limit == Limit.FLOOR) return cls.getSimpleName() + "@" + Dungeon.depth;
			if (limit == Limit.REGION) return cls.getSimpleName() + "#" + ((Dungeon.depth - 1) / 5);
			return null;
		}
		//지금 더 살 수 있는 수 (제한 없으면 -1)
		int left(){
			int l = -1;
			if (limit != Limit.NONE){
				HighRollerSlots hs = Dungeon.hero == null ? null : Dungeon.hero.buff( HighRollerSlots.class );
				int got = hs == null ? 0 : hs.bought( periodKey() );
				l = Math.max( 0, perPeriod - got );
			}
			if (maxHeld > 0){
				int h = Math.max( 0, maxHeld - owned( cls ) );
				l = l < 0 ? h : Math.min( l, h );
			}
			return l;
		}
		boolean soldOut(){ return left() == 0; }
		boolean limited(){ return limit != Limit.NONE || maxHeld > 0; }
	}

	public enum Cat {
		ALL( ItemSpriteSheet.PLATINUM_CHIP ), TONIC( ItemSpriteSheet.TONIC_FORTUNE ), FOOD( ItemSpriteSheet.PLAT_MACARON ),
		SUPPLY( ItemSpriteSheet.LUCKY_DIE ), CHARM( ItemSpriteSheet.CHARM_RIBBON ), TALISMAN( ItemSpriteSheet.TALISMAN_FIRE ),
		GOLD( ItemSpriteSheet.GOLD_HOURGLASS );
		public final int icon;
		Cat( int icon ){ this.icon = icon; }
		public String title(){ return Messages.get( WndPlatinumShop.class, "cat_" + name().toLowerCase( java.util.Locale.ENGLISH ) ); }
	}

	public static final Entry[] CATALOG = {
			new Entry( Cat.TONIC, ReversalTonic.class, 18 ),
			new Entry( Cat.TONIC, FortuneTonic.class, 15 ),
			new Entry( Cat.TONIC, LastStandTonic.class, 30 ).limit( Limit.FLOOR, 1, 0 ),
			new Entry( Cat.TONIC, FocusTonic.class, 20 ),
			new Entry( Cat.FOOD, PlatinumSteak.class, 35 ).limit( Limit.FLOOR, 1, 0 ),
			new Entry( Cat.FOOD, GildedMacaron.class, 12 ),
			new Entry( Cat.FOOD, CarrotCake.class, 16 ),
			new Entry( Cat.FOOD, JackpotCocktail.class, 18 ),
			new Entry( Cat.SUPPLY, ArcanaCard.class, 22 ),
			new Entry( Cat.SUPPLY, LuckyDie.class, 14 ),
			new Entry( Cat.SUPPLY, EscapeChip.class, 16 ),
			new Entry( Cat.SUPPLY, SmokeCard.class, 10 ),
			new Entry( Cat.SUPPLY, FirstAidBandage.class, 12 ),
			new Entry( Cat.SUPPLY, MiniAnkh.class, 120 ).limit( Limit.REGION, 1, 1 ),
			new Entry( Cat.CHARM, WhetstoneCharm.class, 45 ),
			new Entry( Cat.CHARM, FeatherCharm.class, 40 ),
			new Entry( Cat.CHARM, RibbonCharm.class, 45 ),
			new Entry( Cat.CHARM, ChipCharm.class, 35 ),
			new Entry( Cat.CHARM, BellCharm.class, 40 ),
			new Entry( Cat.CHARM, KnotCharm.class, 40 ),
			new Entry( Cat.CHARM, FangCharm.class, 40 ),
			new Entry( Cat.TALISMAN, FireTalisman.class, 12 ),
			new Entry( Cat.TALISMAN, PoisonTalisman.class, 12 ),
			new Entry( Cat.TALISMAN, ParalysisTalisman.class, 15 ),
			new Entry( Cat.TALISMAN, FrostTalisman.class, 12 ),
			new Entry( Cat.TALISMAN, ShockTalisman.class, 12 ),
			new Entry( Cat.GOLD, GoldenCenser.class, 70 ).limit( Limit.NONE, 0, 1 ),
			new Entry( Cat.GOLD, GildedSeal.class, 80 ).limit( Limit.NONE, 0, 1 ),
			new Entry( Cat.GOLD, GoldenHourglass.class, 85 ).limit( Limit.NONE, 0, 1 ),
			new Entry( Cat.GOLD, GoldenScales.class, 110 ).limit( Limit.NONE, 0, 1 ),
	};

	private static Cat lastCat = Cat.ALL;

	private Cat cat;
	private int page = 0;
	private Entry selected;
	private int rows;
	private boolean landscape;
	private int detailH = 62;

	//자리
	private float tabsX, tabsY, gridX, gridY, gridW, gridH, detailX, detailY, detailW;
	private float speechX, speechY, speechW, speechBottom, speechTop;

	private RenderedTextBlock speech, chipsText;
	private NinePatch bubble, nameTag;
	private RenderedTextBlock nameText;
	private Image tail;
	private boolean tagFull = false;
	private final ArrayList<Gizmo> dynamic = new ArrayList<>();

	public WndPlatinumShop(){
		super();
		cat = lastCat;
		landscape = PixelScene.landscape() && PixelScene.uiCamera.width >= 230;
		float availH = PixelScene.uiCamera.height - 20;

		int width, height;
		if (!landscape){
			// ── 세로: 머리 60 / 탭 / 안쪽 판(칸) / 자세히 62 ──
			width = BODY_W;
			rows = availH >= 257 ? 3 : 2;
			buildHeaderH( 0, 0, BODY_W, 60 );
			tabsX = 3; tabsY = 62;
			gridX = 0; gridY = 78; gridW = BODY_W;
			gridH = rows * (CARD_H + CARD_GAP_Y) + 19;
			detailX = 0; detailY = gridY + gridH + 2; detailW = BODY_W;
			height = (int) (detailY + detailH);
		} else {
			// ── 가로: 왼쪽(주인·자세히) / 오른쪽(탭·칸) ──
			int left = 88;
			width = left + 4 + BODY_W;
			float headH = availH >= 172 ? 94 : 68;
			detailH = 74;
			buildHeaderV( 0, 0, left, headH );
			detailX = 0; detailY = headH + 2; detailW = left;
			height = (int) (detailY + detailH);
			tabsX = left + 4 + 3; tabsY = 0;
			gridX = left + 4; gridY = 16; gridW = BODY_W;
			gridH = height - gridY;
			rows = Math.max( 2, Math.min( 4, (int) ((gridH - 19) / (CARD_H + CARD_GAP_Y)) ) );
		}
		resize( width, height );
		selectFirst();
		rebuild();
		greet();
	}

	private static NinePatch patch( int[] r ){
		return new NinePatch( Assets.Interfaces.PLATINUM_SHOP, r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7] );
	}

	private static NinePatch patch( int[] r, float x, float y, float w, float h ){
		NinePatch p = patch( r );
		p.x = x; p.y = y; p.size( w, h );
		return p;
	}

	private Image chipIcon(){
		return new Image( Assets.Interfaces.PLATINUM_SHOP, 176, 0, 7, 7 );
	}

	//주인 그림: 사용자가 준 GPT 그림을 원래 도트 격자 가까이 줄인 110x100을 1/2로 그림 (게임 안 55x50)
	private Image keeper(){
		Image k = new Image( Assets.Interfaces.PLATINUM_KEEPER );
		k.scale.set( 0.5f );
		HeroSprite.smooth( k.texture, 0.5f );
		return k;
	}

	private Image keeperImg;
	private float keeperY, hop = 0;

	private void addKeeper( Image k ){
		keeperImg = k;
		keeperY = k.y;
		add( k );
		//주인을 누르면 한 마디 (살짝 폴짝)
		PointerArea tap = new PointerArea( k.x, k.y, 55, 50 ){
			@Override
			protected void onClick( PointerEvent event ) {
				hop = 0.18f;
				Sample.INSTANCE.play( Assets.Sounds.CLICK, 0.6f, 1.4f );
				say( pick( "idle", IDLE ) );
			}
		};
		add( tap );
	}

	//머리 판 안쪽의 라운지 벽 (platinum_lounge.png: 세로 120x52, 가로 80x86)
	private void addLounge( float x, float y, boolean tall, float h ){
		Image wall = tall ? new Image( Assets.Interfaces.PLATINUM_LOUNGE, 128, 86 - (int) h, 80, (int) h )
				: new Image( Assets.Interfaces.PLATINUM_LOUNGE, 0, 0, 120, 52 );
		wall.x = x; wall.y = y;
		add( wall );
	}

	// ---- 머리 (세로 화면: 가로로 긴 판) ----
	private void buildHeaderH( float x, float y, float w, float h ){
		add( patch( PANEL, x, y, w, h ) );
		addLounge( x + 4, y + 4, false, 52 );
		Image k = keeper();
		k.x = x + 4; k.y = y + h - 4 - 50;
		addKeeper( k );

		//이름은 말풍선 이름표에 ('바니 - 상점 주인'), 가진 칩은 칸 판 아래 줄 왼쪽에 (말풍선이 머리 판 높이를 다 쓰게)
		buildPill( 0, 0 );
		pillLeft = true;

		//말풍선은 주인 오른쪽 어깨에 걸치고, 아래쪽에 붙어 대사가 길면 위로 늘어남 (위 판 테두리 바로 밑까지)
		speechX = x + 46; speechW = w - 46 - 5; speechBottom = y + h - 5; speechTop = y + 11;
		tagFull = true;
		buildBubble();
	}

	// ---- 머리 (가로 화면: 세로로 긴 판) ----
	private void buildHeaderV( float x, float y, float w, float h ){
		add( patch( PANEL, x, y, w, h ) );
		addLounge( x + 4, y + 4, true, h - 8 );
		RenderedTextBlock name = PixelScene.renderTextBlock( Messages.get( this, "title" ), 7 );
		name.hardlight( GOLD );
		name.setPos( x + 7, y + 6 );
		PixelScene.align( name );
		add( name );
		buildPill( x + w - 6, y + 5 );
		Image k = keeper();
		k.x = x + (w - 55) / 2f; k.y = y + 16;
		addKeeper( k );
		if (h >= 90){
			speechX = x + 5; speechW = w - 10; speechBottom = y + h - 5; speechTop = y + 20;
			buildBubble();
		}
	}

	private void buildBubble(){
		bubble = new NinePatch( Assets.Interfaces.PLATINUM_SHOP, 0, 32, 24, 20, 7 );
		add( bubble );
		if (!landscape){
			tail = new Image( Assets.Interfaces.PLATINUM_SHOP, 24, 38, 7, 7 );
			add( tail );
		}
		//대사는 원래 글꼴 그대로. 원래 글꼴은 글자마다 검은 테두리가 있어서, 어두운 말풍선 위에 밝은 크림색 글자로 또렷하게
		speech = PixelScene.renderTextBlock( "", 7 );
		speech.hardlight( 0xFFF2DC );
		add( speech );
		//말풍선 왼쪽 위 이름표
		nameTag = new NinePatch( Assets.Interfaces.PLATINUM_SHOP, 32, 32, 14, 9, 4 );
		add( nameTag );
		nameText = PixelScene.renderTextBlock( Messages.get( this, tagFull ? "keeper_tag" : "keeper_name" ), 6 );
		nameText.hardlight( 0xFFE8A0 );
		add( nameText );
	}

	private void say( String text ){
		if (speech == null) return;
		idle = 0;
		speech.maxWidth( (int) speechW - 12 );
		speech.text( text );
		float bh = Math.max( 18, Math.min( speechBottom - speechTop, speech.height() + 12 ) );
		speechY = speechBottom - bh;
		bubble.x = speechX; bubble.y = speechY;
		bubble.size( speechW, bh );
		speech.setPos( speechX + 6, speechY + (bh - speech.height()) / 2f + 1 );
		PixelScene.align( speech );
		if (tail != null){ tail.x = speechX - 5; tail.y = speechBottom - 13; }
		float tw = nameText.width() + 8;
		nameTag.x = speechX + 4; nameTag.y = speechY - 6;
		nameTag.size( tw, 11 );
		nameText.setPos( nameTag.x + 4, nameTag.y + (11 - nameText.height()) / 2f );
		PixelScene.align( nameText );
	}

	//대사 고르기: 같은 말을 연달아 하지 않음
	private static final int GREET = 12, RICH = 6, THANKS = 10, POOR = 6, IDLE = 16;
	private String lastLine = "";
	private String pick( String key, int n ){
		String s;
		int guard = 0;
		do { s = Messages.get( this, key + "_" + Random.Int( n ) ); } while (s.equals( lastLine ) && guard++ < 5);
		lastLine = s;
		return s;
	}

	private void greet(){
		if (Dungeon.platinum >= 150 && Random.Int( 2 ) == 0) say( pick( "rich", RICH ) );
		else if (Dungeon.platinum < 12) say( pick( "poor", POOR ) );
		else say( pick( "greet", GREET ) );
	}

	private float idle = 0, time = 0, pop = 0;
	private NinePatch selBg;
	private ItemSprite bigSprite;

	@Override
	public synchronized void update() {
		super.update();
		float dt = Game.elapsed;
		time += dt;
		//가만히 있으면 가끔 혼잣말
		idle += dt;
		if (idle > 16f) say( pick( "idle", IDLE ) );
		if (keeperImg != null){
			if (hop > 0){
				hop -= dt;
				keeperImg.y = keeperY - (hop > 0.09f ? 2 : 1);
			} else keeperImg.y = keeperY;
		}
		//고른 칸의 금테가 천천히 숨 쉬듯 빛남
		if (selBg != null) selBg.brightness( 1.05f + 0.15f * (float) Math.sin( time * 3.2f ) );
		//산 물건 그림이 톡 튀어 오름
		if (bigSprite != null && pop > 0){
			pop = Math.max( 0, pop - dt );
			float s = 1f + 0.35f * (pop / 0.25f);
			bigSprite.scale.set( s );
		}
	}

	private NinePatch pill;
	private Image pillIcon;
	private float pillRight, pillY;
	private boolean pillLeft = false;   //세로 화면: 칸 판 아래 줄 왼쪽에 (왼쪽 끝 기준)

	private void buildPill( float right, float y ){
		chipsText = PixelScene.renderTextBlock( "", 7 );
		chipsText.hardlight( CHIPC );
		pillRight = right; pillY = y;
		pill = patch( PILL );
		add( pill );
		pillIcon = chipIcon();
		add( pillIcon );
		add( chipsText );
		refreshChips();
	}

	private void refreshChips(){
		chipsText.text( Integer.toString( Dungeon.platinum ) );
		float w = chipsText.width() + 7 + 10;
		pill.x = pillLeft ? pillRight : pillRight - w; pill.y = pillY; pill.size( w, 11 );
		pillIcon.x = pill.x + 3; pillIcon.y = pillY + 2;
		chipsText.setPos( pillIcon.x + 9, pillY + (11 - chipsText.height()) / 2f );
		PixelScene.align( chipsText );
	}

	// ---- 상태 ----

	private int perPage(){ return rows * 4; }

	private ArrayList<Entry> shown(){
		ArrayList<Entry> out = new ArrayList<>();
		for (Entry e : CATALOG) if (cat == Cat.ALL || e.cat == cat) out.add( e );
		return out;
	}

	private void selectFirst(){
		ArrayList<Entry> s = shown();
		int from = page * perPage();
		selected = s.isEmpty() ? null : s.get( Math.min( from, s.size() - 1 ) );
	}

	private static int owned( Class<? extends Item> cls ){
		if (Dungeon.hero == null) return 0;
		int n = 0;
		for (Item i : Dungeon.hero.belongings.getAllItems( (Class<Item>) cls )) n += i.quantity();
		return n;
	}

	//탭·칸·자세히 칸을 새로 만듦. 뺀 것은 꼭 destroy() — 단추의 누름 판(PointerArea)이 입력 신호에서 빠져야 함
	//(12-20 고침: 예전엔 빼기만 해서, 닫은 상점 창의 옛 탭이 계속 눌려 rebuild를 부르고 튕겼음)
	private void rebuild(){
		if (members == null) return;   //이미 닫힌 창
		for (Gizmo g : dynamic){
			remove( g );
			g.destroy();
		}
		dynamic.clear();
		selBg = null; bigSprite = null;
		buildTabsAndGrid();
		buildDetail();
	}

	private <T extends Gizmo> T dyn( T g ){
		add( g );
		dynamic.add( g );
		return g;
	}

	// ---- 탭 + 안쪽 판 ----
	//안 고른 탭 → 안쪽 판 → 고른 탭 순서로 깔아서, 고른 탭이 판의 윗테를 덮고 판과 이어져 보이게 함 (원작 탭 창처럼)
	private void buildTabsAndGrid(){
		Cat[] cats = Cat.values();
		float span = BODY_W - 6;
		float tw = 16;
		float gap = (span - cats.length * tw) / (cats.length - 1);
		Tab selTab = null;
		for (int i = 0; i < cats.length; i++){
			Cat c = cats[i];
			float tx = tabsX + i * (tw + gap);
			if (c == cat){
				selTab = new Tab( c, true );
				selTab.setRect( tx, tabsY, tw, 19 );
			} else {
				Tab t = dyn( new Tab( c, false ) );
				t.setRect( tx, tabsY + 2, tw, 14 );
			}
		}
		dyn( patch( GRID, gridX, gridY, gridW, gridH ) );
		if (selTab != null) dyn( selTab );
		buildGrid();
	}

	private class Tab extends Button {
		private final Cat c;
		private final boolean sel;
		private NinePatch bg;
		private ItemSprite icon;
		Tab( Cat c, boolean sel ){
			super();
			this.c = c;
			this.sel = sel;
			bg = patch( sel ? TAB_SEL : TAB );
			add( bg );
			icon = new ItemSprite( c.icon );
			if (!sel) icon.alpha( 0.7f );
			add( icon );
		}
		@Override
		protected void layout() {
			super.layout();
			bg.x = x; bg.y = y; bg.size( width, height );
			icon.x = x + (width - icon.width()) / 2f;
			icon.y = y + (sel ? 1 : 0) + (14 - icon.height()) / 2f;
			PixelScene.align( icon );
		}
		@Override
		protected void onClick() {
			if (cat == c) return;
			Sample.INSTANCE.play( Assets.Sounds.CLICK );
			cat = c; lastCat = c; page = 0;
			selectFirst();
			rebuild();
			say( Messages.get( WndPlatinumShop.class, "cat_say_" + c.name().toLowerCase( java.util.Locale.ENGLISH ) ) );
		}
		@Override
		protected String hoverText() { return c.title(); }
	}

	// ---- 칸 ----
	private void buildGrid(){
		ArrayList<Entry> s = shown();
		int per = perPage();
		int pages = Math.max( 1, (s.size() + per - 1) / per );
		page = Math.max( 0, Math.min( page, pages - 1 ) );
		float inX = gridX + 5, inY = gridY + 5;
		float gap = (gridW - 10 - 4 * CARD_W) / 3f;
		for (int k = page * per; k < Math.min( s.size(), (page + 1) * per ); k++){
			int n = k - page * per;
			Card c = dyn( new Card( s.get( k ) ) );
			c.setRect( inX + (n % 4) * (CARD_W + gap), inY + (n / 4) * (CARD_H + CARD_GAP_Y), CARD_W, CARD_H );
		}
		//아래 줄: 분류 이름·수 | 쪽 넘김
		float py = gridY + gridH - 13;
		dyn( patch( DIV, gridX + 5, py - 3, gridW - 10, 3 ) );
		if (pillLeft){
			//세로 화면: 아래 줄 왼쪽에 가진 칩
			pillRight = gridX + 6; pillY = py - 1;
			refreshChips();
			pill.parent.bringToFront( pill ); pillIcon.parent.bringToFront( pillIcon ); chipsText.parent.bringToFront( chipsText );
		} else {
			RenderedTextBlock label = dyn( PixelScene.renderTextBlock( Messages.get( this, "count", cat.title(), s.size() ), 6 ) );
			label.hardlight( DIM );
			label.setPos( gridX + 7, py + (9 - label.height()) / 2f );
			PixelScene.align( label );
		}
		if (pages > 1){
			RenderedTextBlock pg = dyn( PixelScene.renderTextBlock( (page + 1) + "/" + pages, 6 ) );
			pg.hardlight( CREAM );
			float right = gridX + gridW - 7;
			Arrow next = dyn( new Arrow( false, page < pages - 1, +1 ) );
			next.setRect( right - 9, py - 1, 9, 11 );
			pg.setPos( next.left() - 3 - pg.width(), py + (9 - pg.height()) / 2f );
			PixelScene.align( pg );
			Arrow prev = dyn( new Arrow( true, page > 0, -1 ) );
			prev.setRect( pg.left() - 3 - 9, py - 1, 9, 11 );
		}
	}

	private class Arrow extends Button {
		private Image img;
		private final boolean on;
		private final int dir;
		Arrow( boolean left, boolean on, int dir ){
			super();
			this.on = on; this.dir = dir;
			int sx = (on ? 208 : 220) + (left ? 0 : 6);
			img = new Image( Assets.Interfaces.PLATINUM_SHOP, sx, 14, 5, 7 );
			add( img );
		}
		@Override
		protected void layout() {
			super.layout();
			img.x = x + (width - 5) / 2f; img.y = y + (height - 7) / 2f;
			PixelScene.align( img );
		}
		@Override
		protected void onPointerDown() { if (on) img.brightness( 1.4f ); }
		@Override
		protected void onPointerUp() { img.resetColor(); }
		@Override
		protected void onClick() {
			if (!on) return;
			Sample.INSTANCE.play( Assets.Sounds.CLICK );
			page += dir;
			selectFirst();
			rebuild();
		}
	}

	private class Card extends Button {
		private final Entry e;
		private NinePatch bg, strip, soldBand, haveBg;
		private ItemSprite sprite;
		private Image chip;
		private BitmapText price, have;
		private RenderedTextBlock soldTag;

		Card( Entry e ){
			super();
			this.e = e;
			bg = patch( e == selected ? SLOT_SEL : SLOT );
			add( bg );
			if (e == selected) selBg = bg;
			sprite = new ItemSprite( Reflection.newInstance( e.cls ) );
			add( sprite );
			strip = patch( PRICE );
			add( strip );
			chip = chipIcon();
			add( chip );
			boolean sold = e.soldOut();
			price = new BitmapText( Integer.toString( e.price ), PixelScene.pixelFont );
			price.hardlight( sold ? DIM : (Dungeon.platinum >= e.price ? CHIPC : RED) );
			price.measure();
			add( price );
			if (sold){
				sprite.alpha( 0.35f );
				soldBand = patch( SOLD );
				add( soldBand );
				soldTag = PixelScene.renderTextBlock( Messages.get( WndPlatinumShop.class, "sold_tag" ), 5 );
				soldTag.hardlight( 0xFFF0E0 );
				add( soldTag );
			}
			int o = owned( e.cls );
			if (o > 0){
				haveBg = patch( HAVE );
				add( haveBg );
				have = new BitmapText( "x" + o, PixelScene.pixelFont );
				have.hardlight( GOLD );
				have.measure();
				add( have );
			}
		}

		@Override
		protected void layout() {
			super.layout();
			bg.x = x; bg.y = y; bg.size( width, height );
			sprite.x = x + (width - sprite.width()) / 2f;
			sprite.y = y + 3;
			PixelScene.align( sprite );
			strip.x = x + 2; strip.y = y + height - 11; strip.size( width - 4, 9 );
			float pw = 7 + 2 + price.width();
			chip.x = x + (width - pw) / 2f; chip.y = strip.y + 1;
			PixelScene.align( chip );
			price.x = chip.x + 9; price.y = chip.y + (7 - price.baseLine()) / 2f;
			PixelScene.align( price );
			if (soldBand != null){
				soldBand.x = x + 1; soldBand.y = y + 6; soldBand.size( width - 2, 9 );
				soldTag.setPos( x + (width - soldTag.width()) / 2f, soldBand.y + (9 - soldTag.height()) / 2f );
				PixelScene.align( soldTag );
			}
			if (have != null){
				float hw = have.width() + 4;
				haveBg.x = x + width - hw - 1; haveBg.y = y + 1; haveBg.size( hw, 7 );
				have.x = haveBg.x + 2; have.y = haveBg.y + (7 - have.baseLine()) / 2f;
				PixelScene.align( have );
			}
		}

		@Override
		protected void onPointerDown() { bg.brightness( 1.3f ); }
		@Override
		protected void onPointerUp() { bg.resetColor(); }

		@Override
		protected void onClick() {
			if (selected == e) return;
			Sample.INSTANCE.play( Assets.Sounds.CLICK );
			selected = e;
			rebuild();
			say( Messages.get( WndPlatinumShop.class, "item_" + e.cls.getSimpleName().toLowerCase( java.util.Locale.ENGLISH ) ) );
		}

		@Override
		protected String hoverText() {
			return Messages.titleCase( Reflection.newInstance( e.cls ).name() );
		}
	}

	// ---- 자세히 ----
	private void buildDetail(){
		dyn( patch( PANEL, detailX, detailY, detailW, detailH ) );
		if (selected == null) return;
		final Item it = Reflection.newInstance( selected.cls );
		boolean narrow = detailW < 100;

		//물건 그림은 파인 칸 안에, 누르면 전체 설명
		dyn( patch( INSET, detailX + 6, detailY + 6, 20, 20 ) );
		bigSprite = dyn( new ItemSprite( it ) );
		bigSprite.x = detailX + 8; bigSprite.y = detailY + 8;
		bigSprite.origin.set( 8, 8 );
		Button info = dyn( new Button(){
			@Override
			protected void onClick() {
				GameScene.show( new WndInfoItem( it ) );
			}
		} );
		info.setRect( detailX + 6, detailY + 6, 20, 20 );

		RenderedTextBlock name = dyn( PixelScene.renderTextBlock( Messages.titleCase( it.name() ), 7 ) );
		name.hardlight( GOLD );
		name.maxWidth( (int) detailW - 36 );
		name.setPos( detailX + 30, detailY + 6 );
		PixelScene.align( name );
		String tagText = Messages.get( this, "tag_" + selected.cat.name().toLowerCase( java.util.Locale.ENGLISH ) );
		if (selected.limited()) tagText = Messages.get( this, "limit_" + selected.cls.getSimpleName().toLowerCase( java.util.Locale.ENGLISH ) );
		if (narrow) tagText += " · " + Messages.get( this, "owned", owned( selected.cls ) );
		RenderedTextBlock tag = dyn( PixelScene.renderTextBlock( tagText, 5 ) );
		tag.maxWidth( (int) detailW - 36 );
		tag.hardlight( selected.limited() ? 0xE8B868 : DIM );
		tag.setPos( detailX + 30, name.bottom() + 2 );
		PixelScene.align( tag );

		float divY = Math.max( detailY + 28, tag.bottom() + 2 );
		dyn( patch( DIV, detailX + 6, divY, detailW - 12, 3 ) );

		RenderedTextBlock desc = dyn( PixelScene.renderTextBlock( Messages.get( it, "short" ), 6 ) );
		desc.hardlight( CREAM );
		desc.maxWidth( (int) detailW - 14 );
		desc.setPos( detailX + 7, divY + 5 );
		PixelScene.align( desc );

		// 아래 줄: [칩 값] · 보유 · [사기]
		float by = detailY + detailH - 19;
		final boolean soldOut = selected.soldOut();
		final boolean afford = Dungeon.platinum >= selected.price && !soldOut;
		RenderedTextBlock price = PixelScene.renderTextBlock( Integer.toString( selected.price ), 7 );
		price.hardlight( soldOut ? DIM : (afford ? CHIPC : RED) );
		float pw = 3 + 7 + 2 + price.width() + 4;
		dyn( patch( PILL, detailX + 6, by + 1, pw, 12 ) );
		Image chip = dyn( chipIcon() );
		chip.x = detailX + 9; chip.y = by + 3;
		dyn( price );
		price.setPos( chip.x + 9, by + 1 + (12 - price.height()) / 2f );
		PixelScene.align( price );
		if (!narrow){
			RenderedTextBlock have = dyn( PixelScene.renderTextBlock( Messages.get( this, "owned", owned( selected.cls ) ), 5 ) );
			have.hardlight( DIM );
			have.setPos( detailX + 6 + pw + 4, by + 1 + (12 - have.height()) / 2f );
			PixelScene.align( have );
		}

		final Entry e = selected;
		BuyButton buy = dyn( new BuyButton( soldOut ? Messages.get( this, "sold_out" ) : (afford ? Messages.get( this, "buy" ) : Messages.get( this, "no_chips" )), afford ){
			@Override
			protected void onClick() {
				if (e.soldOut()){
					Sample.INSTANCE.play( Assets.Sounds.CLICK, 1f, 0.7f );
					say( Messages.get( WndPlatinumShop.class, "say_sold_" + e.cls.getSimpleName().toLowerCase( java.util.Locale.ENGLISH ) ) );
				} else if (Dungeon.platinum >= e.price) buy( e );
				else {
					Sample.INSTANCE.play( Assets.Sounds.CLICK, 1f, 0.7f );
					say( pick( "poor", POOR ) );
				}
			}
		} );
		float bw = narrow ? 36 : 46;
		buy.setRect( detailX + detailW - bw - 6, by, bw, 14 );
	}

	private class BuyButton extends Button {
		private NinePatch bg, bgDown;
		private RenderedTextBlock t;
		private final boolean on;
		BuyButton( String text, boolean on ){
			super();
			this.on = on;
			bg = patch( on ? BTN : BTN_OFF );
			add( bg );
			if (on){
				bgDown = patch( BTN_DOWN );
				bgDown.visible = false;
				add( bgDown );
			}
			t = PixelScene.renderTextBlock( text, 6 );
			t.hardlight( on ? 0x3A2008 : 0xD8D0DC );
			add( t );
		}
		@Override
		protected void layout() {
			super.layout();
			bg.x = x; bg.y = y; bg.size( width, height );
			if (bgDown != null){ bgDown.x = x; bgDown.y = y; bgDown.size( width, height ); }
			t.setPos( x + (width - t.width()) / 2f, y + (height - 2 - t.height()) / 2f );
			PixelScene.align( t );
		}
		@Override
		protected void onPointerDown() {
			if (bgDown != null){ bgDown.visible = true; bg.visible = false; t.setPos( t.left(), t.top() + 1 ); }
			else bg.brightness( 1.2f );
		}
		@Override
		protected void onPointerUp() {
			if (bgDown != null){ bgDown.visible = false; bg.visible = true; layout(); }
			else bg.resetColor();
		}
	}

	private void buy( Entry e ){
		if (e.soldOut()) return;
		Item it = Reflection.newInstance( e.cls );
		Dungeon.platinum -= e.price;
		if (e.limit != Limit.NONE){
			HighRollerSlots hs = Dungeon.hero.buff( HighRollerSlots.class );
			if (hs != null) hs.addBought( e.periodKey() );
		}
		if (!it.collect( Dungeon.hero.belongings.backpack )){
			Dungeon.level.drop( it, Dungeon.hero.pos ).sprite.drop();
		}
		Sample.INSTANCE.play( Assets.Sounds.GOLD, 1f, 1.4f );
		GLog.p( Messages.get( this, "bought", it.name(), e.price ) );
		Item.updateQuickslot();
		say( pick( "thanks", THANKS ) );
		refreshChips();
		rebuild();
		pop = 0.25f;
	}
}
