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
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.platinum.*;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.ui.Button;
import com.shatteredpixel.shatteredpixeldungeon.sprites.HeroSprite;
import com.watabou.input.PointerEvent;
import com.watabou.noosa.PointerArea;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.BitmapText;
import com.watabou.noosa.Gizmo;
import com.watabou.noosa.Image;
import com.watabou.noosa.NinePatch;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Random;
import com.watabou.utils.Reflection;

import java.util.ArrayList;

//플래티넘 라운지 '래빗 홀': 위(가로 화면은 왼쪽)에 상점 주인·말풍선·가진 칩, 분류 탭, 물건 카드(그림·값·보유 수),
//아래(가로 화면은 왼쪽 아래)에 고른 물건의 자세한 정보와 [사기]. 창을 다시 열지 않고 그 자리에서 바뀜
public class WndPlatinumShop extends Window {

	//platinum_shop.png 좌표 (tools/art-src/platinum/shop_ui.py)
	private static final int[] PANEL = { 0, 0, 24, 24, 5 };
	private static final int[] CARD = { 24, 0, 24, 24, 4 };
	private static final int[] CARD_SEL = { 48, 0, 24, 24, 4 };
	private static final int[] TAB = { 72, 0, 16, 14, 3 };
	private static final int[] TAB_SEL = { 88, 0, 16, 14, 3 };
	private static final int[] BTN = { 104, 0, 24, 16, 5 };
	private static final int[] BTN_OFF = { 128, 0, 24, 16, 5 };
	private static final int[] BUBBLE = { 152, 0, 16, 16, 4 };
	private static final int[] PILL = { 184, 0, 16, 11, 4 };

	private static final int BODY_W = 128;
	private static final int CARD_W = 30, CARD_H = 32;
	private static final int TAB_H = 18;
	private static final int GOLD = 0xFFD860, CREAM = 0xF4E8D8, DIM = 0x9A8A98, RED = 0xFF6A6A;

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
				com.shatteredpixel.shatteredpixeldungeon.actors.buffs.HighRollerSlots hs = Dungeon.hero == null ? null
						: Dungeon.hero.buff( com.shatteredpixel.shatteredpixeldungeon.actors.buffs.HighRollerSlots.class );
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
	}

	public enum Cat {
		ALL( ItemSpriteSheet.PLATINUM_CHIP ), TONIC( ItemSpriteSheet.TONIC_FORTUNE ), CARD( ItemSpriteSheet.ARCANA_CARD ),
		CHARM( ItemSpriteSheet.CHARM_CHIP ), ANKH( ItemSpriteSheet.MINI_ANKH ), TALISMAN( ItemSpriteSheet.TALISMAN_FIRE );
		public final int icon;
		Cat( int icon ){ this.icon = icon; }
		public String title(){ return Messages.get( WndPlatinumShop.class, "cat_" + name().toLowerCase() ); }
	}

	public static final Entry[] CATALOG = {
			new Entry( Cat.TONIC, ReversalTonic.class, 18 ),
			new Entry( Cat.TONIC, FortuneTonic.class, 15 ),
			new Entry( Cat.TONIC, LastStandTonic.class, 30 ).limit( Limit.FLOOR, 1, 0 ),
			new Entry( Cat.TONIC, FocusTonic.class, 20 ),
			new Entry( Cat.CARD, ArcanaCard.class, 22 ),
			new Entry( Cat.CHARM, WhetstoneCharm.class, 45 ),
			new Entry( Cat.CHARM, FeatherCharm.class, 40 ),
			new Entry( Cat.CHARM, RibbonCharm.class, 45 ),
			new Entry( Cat.CHARM, ChipCharm.class, 35 ),
			new Entry( Cat.CHARM, BellCharm.class, 40 ),
			new Entry( Cat.CHARM, KnotCharm.class, 40 ),
			new Entry( Cat.CHARM, FangCharm.class, 40 ),
			new Entry( Cat.ANKH, MiniAnkh.class, 120 ).limit( Limit.REGION, 1, 1 ),
			new Entry( Cat.TALISMAN, FireTalisman.class, 12 ),
			new Entry( Cat.TALISMAN, PoisonTalisman.class, 12 ),
			new Entry( Cat.TALISMAN, ParalysisTalisman.class, 15 ),
			new Entry( Cat.TALISMAN, FrostTalisman.class, 12 ),
			new Entry( Cat.TALISMAN, ShockTalisman.class, 12 ),
	};

	private static Cat lastCat = Cat.ALL;

	private Cat cat;
	private int page = 0;
	private Entry selected;
	private int rows;
	private boolean landscape;
	private int detailH = 52;

	//자리
	private float gridX, gridY, detailX, detailY, detailW;
	private float speechX, speechY, speechW;

	private RenderedTextBlock speech, chipsText;
	private NinePatch bubble;
	private Image tail;
	private final ArrayList<Gizmo> dynamic = new ArrayList<>();

	public WndPlatinumShop(){
		super();
		cat = lastCat;
		landscape = PixelScene.landscape() && PixelScene.uiCamera.width >= 230;
		float availH = PixelScene.uiCamera.height - 20;

		int width, height;
		if (!landscape){
			// ── 세로: 머리 52 / 탭 / 카드 / 쪽 / 자세히 ──
			width = BODY_W;
			rows = availH >= 250 ? 3 : 2;
			buildHeaderH( 0, 0, BODY_W, 60 );
			float y = 62;
			gridX = 0; gridY = y + TAB_H + 2;
			tabsY = y;
			float gh = rows * (CARD_H + 2) + 10;
			detailX = 0; detailY = gridY + gh; detailW = BODY_W;
			height = (int) (detailY + detailH);
		} else {
			// ── 가로: 왼쪽(주인·자세히) / 오른쪽(탭·카드) ──
			int left = 88;
			width = left + 4 + BODY_W;
			float headH = availH >= 160 ? 94 : 68;
			detailH = 66;
			buildHeaderV( 0, 0, left, headH );
			detailX = 0; detailY = headH + 2; detailW = left;
			height = (int) (detailY + detailH);
			tabsX = left + 4; tabsY = 0;
			gridX = left + 4; gridY = TAB_H + 2;
			rows = Math.max( 2, Math.min( 4, (int) ((height - gridY - 10) / (CARD_H + 2)) ) );
		}
		resize( width, height );
		selectFirst();
		rebuild();
		greet();
	}

	private float tabsX = 0, tabsY = 0;

	private static NinePatch patch( int[] r ){
		return new NinePatch( Assets.Interfaces.PLATINUM_SHOP, r[0], r[1], r[2], r[3], r[4] );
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

	// ---- 머리 (세로 화면: 가로로 긴 판) ----
	private void buildHeaderH( float x, float y, float w, float h ){
		NinePatch bg = patch( PANEL );
		bg.x = x; bg.y = y; bg.size( w, h );
		add( bg );
		Image k = keeper();
		k.x = x + 2; k.y = y + h - 50 - 1;
		addKeeper( k );

		//가게 이름은 말풍선 이름표에 ('바니 · 래빗 홀'), 오른쪽 위엔 가진 칩
		buildPill( x + w - 4, y + 3 );

		//말풍선은 주인 오른쪽 어깨에 조금 걸치고, 아래쪽에 붙어 대사가 길면 위로 늘어남
		speechX = x + 50; speechW = w - 50 - 3; speechBottom = y + h - 3; speechTop = y + 10;
		tagFull = true;
		buildBubble();
	}

	// ---- 머리 (가로 화면: 세로로 긴 판) ----
	private void buildHeaderV( float x, float y, float w, float h ){
		NinePatch bg = patch( PANEL );
		bg.x = x; bg.y = y; bg.size( w, h );
		add( bg );
		RenderedTextBlock name = PixelScene.renderTextBlock( Messages.get( this, "title" ), 8 );
		name.hardlight( GOLD );
		name.setPos( x + 5, y + 4 );
		add( name );
		buildPill( x + w - 4, y + 3 );
		Image k = keeper();
		k.x = x + (w - 55) / 2f; k.y = y + 15;
		addKeeper( k );
		if (h >= 90){
			speechX = x + 3; speechW = w - 6; speechBottom = y + h - 3; speechTop = y + 18;
			buildBubble();
		}
	}

	private float speechBottom, speechTop;
	private boolean tagFull = false;
	private NinePatch nameTag;
	private RenderedTextBlock nameText;

	private void buildBubble(){
		bubble = new NinePatch( Assets.Interfaces.PLATINUM_SHOP, 0, 32, 24, 20, 7 );
		add( bubble );
		if (!landscape){
			tail = new Image( Assets.Interfaces.PLATINUM_SHOP, 24, 38, 7, 7 );
			add( tail );
		}
		speech = PixelScene.renderTextBlock( "", 7 );
		speech.hardlight( 0x24100C );
		add( speech );
		//말풍선 왼쪽 위 이름표
		nameTag = new NinePatch( Assets.Interfaces.PLATINUM_SHOP, 32, 32, 14, 9, 4 );
		add( nameTag );
		nameText = PixelScene.renderTextBlock( Messages.get( this, tagFull ? "keeper_tag" : "keeper_name" ), 5 );
		nameText.hardlight( 0xFFE8A0 );
		add( nameText );
	}

	private void say( String text ){
		if (speech == null) return;
		idle = 0;
		speech.maxWidth( (int) speechW - 9 );
		speech.text( text );
		float bh = Math.max( 18, Math.min( speechBottom - speechTop, speech.height() + 9 ) );
		speechY = speechBottom - bh;
		bubble.x = speechX; bubble.y = speechY;
		bubble.size( speechW, bh );
		speech.setPos( speechX + 5, speechY + (bh - speech.height()) / 2f );
		PixelScene.align( speech );
		if (tail != null){ tail.x = speechX - 5; tail.y = speechBottom - 13; }
		float tw = nameText.width() + 8;
		nameTag.x = speechX + 4; nameTag.y = speechY - 5;
		nameTag.size( tw, 9 );
		nameText.setPos( nameTag.x + 4, nameTag.y + (9 - nameText.height()) / 2f );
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

	private float idle = 0;

	@Override
	public synchronized void update() {
		super.update();
		float dt = com.watabou.noosa.Game.elapsed;
		//가만히 있으면 가끔 혼잣말
		idle += dt;
		if (idle > 16f) say( pick( "idle", IDLE ) );
		if (keeperImg != null){
			if (hop > 0){
				hop -= dt;
				keeperImg.y = keeperY - (hop > 0.09f ? 2 : 1);
			} else keeperImg.y = keeperY;
		}
	}

	private void buildPill( float right, float y ){
		chipsText = PixelScene.renderTextBlock( "", 7 );
		chipsText.hardlight( 0xE8F0FF );
		pillRight = right; pillY = y;
		pill = patch( PILL );
		add( pill );
		pillIcon = chipIcon();
		add( pillIcon );
		add( chipsText );
		refreshChips();
	}

	private NinePatch pill;
	private Image pillIcon;
	private float pillRight, pillY;

	private void refreshChips(){
		chipsText.text( Integer.toString( Dungeon.platinum ) );
		float w = chipsText.width() + 7 + 10;
		pill.x = pillRight - w; pill.y = pillY; pill.size( w, 11 );
		pillIcon.x = pill.x + 3; pillIcon.y = pillY + 2;
		chipsText.setPos( pillIcon.x + 9, pillY + (11 - chipsText.height()) / 2f );
		PixelScene.align( chipsText );
	}

	// ---- 상태 ----

	private ArrayList<Entry> shown(){
		ArrayList<Entry> out = new ArrayList<>();
		for (Entry e : CATALOG) if (cat == Cat.ALL || e.cat == cat) out.add( e );
		return out;
	}

	private void selectFirst(){
		ArrayList<Entry> s = shown();
		int per = rows * 4;
		int from = page * per;
		selected = s.isEmpty() ? null : s.get( Math.min( from, s.size() - 1 ) );
	}

	private static int owned( Class<? extends Item> cls ){
		if (Dungeon.hero == null) return 0;
		int n = 0;
		for (Item i : Dungeon.hero.belongings.getAllItems( (Class<Item>) cls )) n += i.quantity();
		return n;
	}

	//탭·카드·자세히 칸을 새로 만듦. 뺀 것은 꼭 destroy() — 단추의 누름 판(PointerArea)이 입력 신호에서 빠져야 함
	//(12-20 고침: 예전엔 빼기만 해서, 닫은 상점 창의 옛 탭이 계속 눌려 rebuild를 부르고 튕겼음)
	private void rebuild(){
		if (members == null) return;   //이미 닫힌 창
		for (Gizmo g : dynamic){
			remove( g );
			g.destroy();
		}
		dynamic.clear();
		buildTabs();
		buildGrid();
		buildDetail();
	}

	private <T extends Gizmo> T dyn( T g ){
		add( g );
		dynamic.add( g );
		return g;
	}

	// ---- 탭 ----
	private void buildTabs(){
		Cat[] cats = Cat.values();
		float tw = (BODY_W - (cats.length - 1)) / (float) cats.length;
		for (int i = 0; i < cats.length; i++){
			final Cat c = cats[i];
			Tab t = dyn( new Tab( c, c == cat ) );
			t.setRect( tabsX + i * (tw + 1), tabsY, tw, TAB_H );
		}
	}

	private class Tab extends Button {
		private final Cat c;
		private NinePatch bg;
		private ItemSprite icon;
		Tab( Cat c, boolean sel ){
			super();
			this.c = c;
			bg = patch( sel ? TAB_SEL : TAB );
			add( bg );
			icon = new ItemSprite( c.icon );
			if (!sel) icon.alpha( 0.6f );
			add( icon );
		}
		@Override
		protected void layout() {
			super.layout();
			bg.x = x; bg.y = y; bg.size( width, height );
			icon.x = x + (width - icon.width()) / 2f;
			icon.y = y + (height - icon.height()) / 2f;
			PixelScene.align( icon );
		}
		@Override
		protected void onClick() {
			if (cat == c) return;
			Sample.INSTANCE.play( Assets.Sounds.CLICK );
			cat = c; lastCat = c; page = 0;
			selectFirst();
			rebuild();
			say( Messages.get( WndPlatinumShop.class, "cat_say_" + c.name().toLowerCase() ) );
		}
		@Override
		protected String hoverText() { return c.title(); }
	}

	// ---- 카드 ----
	private void buildGrid(){
		ArrayList<Entry> s = shown();
		int per = rows * 4;
		int pages = Math.max( 1, (s.size() + per - 1) / per );
		page = Math.max( 0, Math.min( page, pages - 1 ) );
		float gap = (BODY_W - 4 * CARD_W) / 3f;
		for (int k = page * per; k < Math.min( s.size(), (page + 1) * per ); k++){
			int n = k - page * per;
			Card c = dyn( new Card( s.get( k ) ) );
			c.setRect( gridX + (n % 4) * (CARD_W + gap), gridY + (n / 4) * (CARD_H + 2), CARD_W, CARD_H );
		}
		float py = gridY + rows * (CARD_H + 2);
		//분류 이름과 쪽
		RenderedTextBlock label = dyn( PixelScene.renderTextBlock( Messages.get( this, "count", cat.title(), s.size() ), 6 ) );
		label.hardlight( DIM );
		label.setPos( gridX + 1, py + 1 );
		if (pages > 1){
			RenderedTextBlock pg = dyn( PixelScene.renderTextBlock( (page + 1) + "/" + pages, 6 ) );
			pg.hardlight( CREAM );
			pg.setPos( gridX + BODY_W - 22 - pg.width() / 2f, py + 1 );
			Arrow prev = dyn( new Arrow( "<", page > 0, -1 ) );
			prev.setRect( gridX + BODY_W - 40, py - 1, 10, 10 );
			Arrow next = dyn( new Arrow( ">", page < pages - 1, +1 ) );
			next.setRect( gridX + BODY_W - 10, py - 1, 10, 10 );
		}
	}

	private class Arrow extends Button {
		private RenderedTextBlock t;
		private final boolean on;
		private final int dir;
		Arrow( String s, boolean on, int dir ){
			super();
			this.on = on; this.dir = dir;
			t = PixelScene.renderTextBlock( s, 8 );
			t.hardlight( on ? GOLD : 0x554455 );
			add( t );
		}
		@Override
		protected void layout() {
			super.layout();
			t.setPos( x + (width - t.width()) / 2f, y + (height - t.height()) / 2f );
			PixelScene.align( t );
		}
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
		private NinePatch bg;
		private ItemSprite sprite;
		private Image chip;
		private BitmapText price, have;
		private RenderedTextBlock soldTag;

		Card( Entry e ){
			super();
			this.e = e;
			bg = patch( e == selected ? CARD_SEL : CARD );
			add( bg );
			sprite = new ItemSprite( Reflection.newInstance( e.cls ) );
			add( sprite );
			chip = chipIcon();
			add( chip );
			price = new BitmapText( Integer.toString( e.price ), PixelScene.pixelFont );
			price.hardlight( Dungeon.platinum >= e.price ? 0xE8F0FF : RED );
			if (e.soldOut()){
				sprite.alpha( 0.35f );
				soldTag = PixelScene.renderTextBlock( Messages.get( WndPlatinumShop.class, "sold_tag" ), 5 );
				soldTag.hardlight( 0xFF7070 );
				add( soldTag );
			}
			price.measure();
			add( price );
			int o = owned( e.cls );
			if (o > 0){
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
			float pw = 7 + 2 + price.width();
			chip.x = x + (width - pw) / 2f; chip.y = y + height - 10;
			PixelScene.align( chip );
			price.x = chip.x + 9; price.y = chip.y + (7 - price.baseLine()) / 2f;
			PixelScene.align( price );
			if (soldTag != null){
				soldTag.setPos( x + (width - soldTag.width()) / 2f, y + 9 );
				PixelScene.align( soldTag );
			}
			if (have != null){
				have.x = x + width - 3 - have.width(); have.y = y + 2;
				PixelScene.align( have );
			}
		}

		@Override
		protected void onClick() {
			if (selected == e) return;
			Sample.INSTANCE.play( Assets.Sounds.CLICK );
			selected = e;
			rebuild();
			say( Messages.get( WndPlatinumShop.class, "item_" + e.cls.getSimpleName().toLowerCase() ) );
		}

		@Override
		protected String hoverText() {
			return Messages.titleCase( Reflection.newInstance( e.cls ).name() );
		}
	}

	// ---- 자세히 ----
	private void buildDetail(){
		NinePatch bg = dyn( patch( PANEL ) );
		bg.x = detailX; bg.y = detailY; bg.size( detailW, detailH );
		if (selected == null) return;
		final Item it = Reflection.newInstance( selected.cls );

		ItemSprite big = dyn( new ItemSprite( it ) );
		big.x = detailX + 6; big.y = detailY + 5;
		Button info = dyn( new Button(){
			@Override
			protected void onClick() {
				GameScene.show( new WndInfoItem( it ) );
			}
		} );
		info.setRect( detailX + 4, detailY + 4, 20, 20 );

		RenderedTextBlock name = dyn( PixelScene.renderTextBlock( Messages.titleCase( it.name() ), 7 ) );
		name.hardlight( GOLD );
		name.maxWidth( (int) detailW - 30 );
		name.setPos( detailX + 25, detailY + 5 );
		boolean narrow = detailW < 100;
		String tagText = Messages.get( this, "tag_" + selected.cat.name().toLowerCase() );
		if (selected.limit != Limit.NONE || selected.maxHeld > 0){
			tagText = Messages.get( this, "limit_" + selected.cls.getSimpleName().toLowerCase() );
		}
		if (narrow) tagText += " · " + Messages.get( this, "owned", owned( selected.cls ) );
		RenderedTextBlock tag = dyn( PixelScene.renderTextBlock( tagText, 5 ) );
		tag.maxWidth( (int) detailW - 30 );
		tag.hardlight( DIM );
		tag.setPos( detailX + 25, name.bottom() + 1 );

		RenderedTextBlock desc = dyn( PixelScene.renderTextBlock( Messages.get( it, "short" ), 6 ) );
		desc.hardlight( CREAM );
		desc.maxWidth( (int) detailW - 12 );
		desc.setPos( detailX + 6, Math.max( detailY + 22, tag.bottom() + 2 ) );

		// 아래 줄: 값 · 보유 · [사기]
		float by = detailY + detailH - 16;
		final boolean soldOut = selected.soldOut();
		final boolean afford = Dungeon.platinum >= selected.price && !soldOut;
		Image chip = dyn( chipIcon() );
		chip.x = detailX + 6; chip.y = by + 4;
		RenderedTextBlock price = dyn( PixelScene.renderTextBlock( Integer.toString( selected.price ), 8 ) );
		price.hardlight( afford ? 0xE8F0FF : RED );
		price.setPos( chip.x + 9, by + (15 - price.height()) / 2f );
		PixelScene.align( price );
		if (!narrow){
			RenderedTextBlock have = dyn( PixelScene.renderTextBlock( Messages.get( this, "owned", owned( selected.cls ) ), 5 ) );
			have.hardlight( DIM );
			have.setPos( price.right() + 4, by + (15 - have.height()) / 2f + 1 );
		}

		final Entry e = selected;
		BuyButton buy = dyn( new BuyButton( soldOut ? Messages.get( this, "sold_out" ) : (afford ? Messages.get( this, "buy" ) : Messages.get( this, "no_chips" )), afford ){
			@Override
			protected void onClick() {
				if (e.soldOut()){
					Sample.INSTANCE.play( Assets.Sounds.CLICK, 1f, 0.7f );
					say( Messages.get( WndPlatinumShop.class, "say_sold_" + e.cls.getSimpleName().toLowerCase() ) );
				} else if (Dungeon.platinum >= e.price) buy( e );
				else {
					Sample.INSTANCE.play( Assets.Sounds.CLICK, 1f, 0.7f );
					say( pick( "poor", POOR ) );
				}
			}
		} );
		float bw = Math.min( 44, detailW / 2f - 4 );
		buy.setRect( detailX + detailW - bw - 5, by, bw, 13 );
	}

	private class BuyButton extends Button {
		private NinePatch bg;
		private RenderedTextBlock t;
		private final boolean on;
		BuyButton( String text, boolean on ){
			super();
			this.on = on;
			bg = patch( on ? BTN : BTN_OFF );
			add( bg );
			t = PixelScene.renderTextBlock( text, 6 );
			t.hardlight( on ? 0x3A2008 : 0xD8D0DC );
			add( t );
		}
		@Override
		protected void layout() {
			super.layout();
			bg.x = x; bg.y = y; bg.size( width, height );
			t.setPos( x + (width - t.width()) / 2f, y + (height - t.height()) / 2f );
			PixelScene.align( t );
		}
		@Override
		protected void onPointerDown() {
			bg.brightness( 1.2f );
		}
		@Override
		protected void onPointerUp() {
			bg.resetColor();
		}
	}

	private void buy( Entry e ){
		if (e.soldOut()) return;
		Item it = Reflection.newInstance( e.cls );
		Dungeon.platinum -= e.price;
		if (e.limit != Limit.NONE){
			com.shatteredpixel.shatteredpixeldungeon.actors.buffs.HighRollerSlots hs =
					Dungeon.hero.buff( com.shatteredpixel.shatteredpixeldungeon.actors.buffs.HighRollerSlots.class );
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
	}
}
