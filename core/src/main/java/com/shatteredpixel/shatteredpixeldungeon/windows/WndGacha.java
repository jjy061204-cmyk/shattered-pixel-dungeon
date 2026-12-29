/*
 * Shattered Pixel Dungeon 모드: 운명의 딜러의 뽑기 창
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.windows;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.LuckyChips;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.Artifact;
import com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.GachaArt;
import com.shatteredpixel.shatteredpixeldungeon.ui.GachaCarousel;
import com.shatteredpixel.shatteredpixeldungeon.ui.RedButton;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.watabou.input.PointerEvent;
import com.watabou.noosa.ColorBlock;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.noosa.PointerArea;
import com.watabou.noosa.audio.Sample;
import com.watabou.noosa.ui.Component;
import com.watabou.utils.Reflection;

import java.util.ArrayList;

//뽑기 창: 위에는 좌우로 넘기는 배너, 아래에는 확률·천장·칩 진행과 뽑기 버튼
public class WndGacha extends Window {

	private static final int WIDTH_P = 150;
	private static final int WIDTH_L = 170;
	private static final int MARGIN = 2;
	private static final int BTN_H = 18;

	private final LuckyChips chips;
	//이 창을 열 때의 배너 차례 (테마 배너 셋 + 골동품 경매 + 행운의 테이블)
	private Gacha.Banner[] display;
	private final int width;
	private final int viewW;

	private RenderedTextBlock title;
	private Image chipIcon;
	private RenderedTextBlock chipText;
	private GachaCarousel carousel;
	private PointerArea leftArrow, rightArrow;
	private final ArrayList<Image> dotsOff = new ArrayList<>();
	private final ArrayList<Image> dotsOn = new ArrayList<>();
	private float dotY;
	private RenderedTextBlock rates, pity, progress;
	private RedButton btnInfo, btnHistory, btnSell, btnOne, btnTen;

	private float pityY;
	private float carouselY;
	private final ColorBlock[] frame = new ColorBlock[8];
	private int shownChips = -1;
	private boolean shownReady;

	public WndGacha( LuckyChips chips ){
		super();
		useMasterSilk();   //모드: 마스터의 비단 뽑기 창
		this.chips = chips;
		//예전 저장: 장비 가방이 없으면 이때 받음
		com.shatteredpixel.shatteredpixeldungeon.items.bags.GearCase.grant( com.shatteredpixel.shatteredpixeldungeon.Dungeon.hero );

		width = Math.min( PixelScene.landscape() ? WIDTH_L : WIDTH_P, (int) PixelScene.uiCamera.width - 10 );
		viewW = Math.min( width, GachaArt.ART_W );

		float pos = 0;

		title = PixelScene.renderTextBlock( Messages.titleCase( Messages.get( this, "title" ) ), 9 );
		title.hardlight( TITLE_COLOR );
		title.setPos( 0, pos + 1 );
		add( title );

		chipText = PixelScene.renderTextBlock( "", 8 );
		add( chipText );
		chipIcon = GachaArt.chip();
		add( chipIcon );

		pos = title.bottom() + 3;

		//배너
		//넘기는 순서: 장비 픽업 셋 → 유물 픽업 → 상시 (마지막에 본 배너부터)
		final Gacha.Banner[] banners = chips.display();
		display = banners;
		Gacha.Banner last = Gacha.Banner.values()[ Math.max( 0, Math.min( Gacha.Banner.values().length - 1, chips.lastBanner ) ) ];
		int start = chips.displayIndex( last );
		carousel = new GachaCarousel( banners.length, start, new GachaCarousel.Listener() {
			@Override
			public void onPageChanged( int page ) {
				chips.lastBanner = banners[page].ordinal();
				Sample.INSTANCE.play( Assets.Sounds.CLICK, 0.5f, 1.3f );
				refresh();
			}

			@Override
			public void onPageTapped( int page ) {
				GameScene.show( new WndGachaInfo( banners[page] ) );
			}
		});
		add( carousel );
		for (int i = 0; i < banners.length; i++){
			BannerPage pg = new BannerPage( banners[i], viewW );
			carousel.content().add( pg );
			pg.setRect( i * viewW, 0, viewW, GachaArt.ART_H );
		}
		carouselY = pos;

		//배너 테두리 (그림 위에 겹쳐 그림: 바깥 어두운 줄 + 안쪽 금줄)
		for (int i = 0; i < frame.length; i++){
			frame[i] = new ColorBlock( 1, 1, i < 4 ? 0xFF1A0C14 : 0xFFC8963C );
			if (i >= 4) frame[i].alpha( 0.85f );
			add( frame[i] );
		}

		//배너 양옆 화살표
		leftArrow = arrow( false );
		rightArrow = arrow( true );

		pos += GachaArt.ART_H + 3;

		//쪽 점 (지금 배너는 길쭉한 점)
		for (int i = 0; i < banners.length; i++){
			Image off = GachaArt.dot( false );
			Image on = GachaArt.dot( true );
			dotsOff.add( off );
			dotsOn.add( on );
			add( off );
			add( on );
		}
		dotY = pos;
		pos += 5;

		rates = PixelScene.renderTextBlock( 6 );
		rates.maxWidth( width );
		add( rates );
		pity = PixelScene.renderTextBlock( 6 );
		pity.maxWidth( width );
		add( pity );
		progress = PixelScene.renderTextBlock( 6 );
		progress.maxWidth( width );
		add( progress );

		btnInfo = new RedButton( Messages.get( this, "info" ), 7 ){
			@Override
			protected void onClick() {
				GameScene.show( new WndGachaInfo( banner() ) );
			}
		};
		add( btnInfo );
		btnHistory = new RedButton( Messages.get( this, "history" ), 7 ){
			@Override
			protected void onClick() {
				GameScene.show( new WndGachaHistory( WndGacha.this.chips ) );
			}
		};
		add( btnHistory );
		//12-20 밤: 뽑은 물건 등을 그 자리에서 금화로 팔기 (상점과 같은 값)
		btnSell = new RedButton( Messages.get( this, "sell" ), 7 ){
			@Override
			protected void onClick() {
				GameScene.selectItem( SELL );
			}
		};
		add( btnSell );

		btnOne = new RedButton( Messages.get( this, "pull_one" ), 7 ){
			@Override
			protected void onClick() {
				pull( 1 );
			}
		};
		btnOne.icon( GachaArt.chip() );
		add( btnOne );
		btnTen = new RedButton( Messages.get( this, "pull_ten" ), 7 ){
			@Override
			protected void onClick() {
				pull( 10 );
			}
		};
		btnTen.icon( GachaArt.chip() );
		btnTen.textColor( 0xFFE080 );
		add( btnTen );

		//글이 줄바꿈될 수 있어서 높이는 글을 채운 뒤에 정함
		refreshTexts();
		pityY = pos;
		float h = layoutBottom( pos );
		resize( width, (int) h );

		//창 자리가 정해진 뒤에 배너 카메라를 맞춤
		placeCarousel();
		layoutDots();
		refresh();
	}

	private PointerArea arrow( final boolean right ){
		final Image img = GachaArt.arrow( right );
		add( img );
		PointerArea area = new PointerArea( img ){
			@Override
			protected void onPointerDown( PointerEvent event ) {
				img.brightness( 1.4f );
			}

			@Override
			protected void onPointerUp( PointerEvent event ) {
				img.resetColor();
			}

			@Override
			protected void onClick( PointerEvent event ) {
				carousel.step( right ? 1 : -1 );
			}
		};
		add( area );
		return area;
	}

	private void placeCarousel(){
		float cx = (width - viewW) / 2f;
		carousel.setRect( cx, carouselY, viewW, GachaArt.ART_H );
		float x0 = cx, y0 = carouselY, x1 = cx + viewW, y1 = carouselY + GachaArt.ART_H;
		//바깥 줄
		frame[0].x = x0;     frame[0].y = y0;     frame[0].size( viewW, 1 );
		frame[1].x = x0;     frame[1].y = y1 - 1; frame[1].size( viewW, 1 );
		frame[2].x = x0;     frame[2].y = y0;     frame[2].size( 1, GachaArt.ART_H );
		frame[3].x = x1 - 1; frame[3].y = y0;     frame[3].size( 1, GachaArt.ART_H );
		//안쪽 금줄
		frame[4].x = x0 + 1; frame[4].y = y0 + 1; frame[4].size( viewW - 2, 1 );
		frame[5].x = x0 + 1; frame[5].y = y1 - 2; frame[5].size( viewW - 2, 1 );
		frame[6].x = x0 + 1; frame[6].y = y0 + 1; frame[6].size( 1, GachaArt.ART_H - 2 );
		frame[7].x = x1 - 2; frame[7].y = y0 + 1; frame[7].size( 1, GachaArt.ART_H - 2 );
		layoutArrows( carouselY );
	}

	private void layoutArrows( float carouselY ){
		float cx = (width - viewW) / 2f;
		Image l = (Image) leftArrow.target;
		Image r = (Image) rightArrow.target;
		l.x = cx + 3;
		l.y = carouselY + (GachaArt.ART_H - l.height()) / 2f;
		r.x = cx + viewW - r.width() - 3;
		r.y = l.y;
		PixelScene.align( l );
		PixelScene.align( r );
	}

	private void layoutDots(){
		int n = dotsOff.size();
		float total = 0;
		for (int i = 0; i < n; i++) total += (i == carousel.page() ? 5 : 3) + (i > 0 ? 2 : 0);
		float x = (width - total) / 2f;
		for (int i = 0; i < n; i++){
			boolean cur = i == carousel.page();
			Image d = cur ? dotsOn.get( i ) : dotsOff.get( i );
			dotsOn.get( i ).visible = cur;
			dotsOff.get( i ).visible = !cur;
			d.x = x;
			d.y = dotY;
			PixelScene.align( d );
			x += d.width() + 2;
		}
	}

	//확률·천장·진행 글과 버튼을 pos부터 차례로 놓고 맨 아래 y를 돌려줌
	private float layoutBottom( float pos ){
		rates.setPos( (width - rates.width()) / 2f, pos );
		pos = rates.bottom() + 2;
		pity.setPos( (width - pity.width()) / 2f, pos );
		pos = pity.bottom() + 2;
		progress.setPos( (width - progress.width()) / 2f, pos );
		pos = progress.bottom() + 4;

		float half = (width - MARGIN) / 2f;
		float third = (width - 2 * MARGIN) / 3f;
		btnInfo.setRect( 0, pos, third, 14 );
		btnHistory.setRect( third + MARGIN, pos, third, 14 );
		btnSell.setRect( 2 * (third + MARGIN), pos, third, 14 );
		pos = btnHistory.bottom() + MARGIN;
		btnOne.setRect( 0, pos, half, BTN_H );
		btnTen.setRect( half + MARGIN, pos, half, BTN_H );
		return btnTen.bottom();
	}

	//판매: 상점에 파는 것과 같은 물건·값 (원작 판매 창을 그대로 씀)
	private static final WndBag.ItemSelector SELL = new WndBag.ItemSelector() {
		@Override
		public String textPrompt() {
			return Messages.get( WndGacha.class, "sell_prompt" );
		}

		@Override
		public boolean itemSelectable( Item item ) {
			return com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.Shopkeeper.canSell( item );
		}

		@Override
		public void onSelect( Item item ) {
			if (item != null && Dungeon.hero != null && Dungeon.hero.isAlive()){
				WndBag parent = GameScene.selectItem( this );
				GameScene.show( new WndTradeItem( item, parent ) );
			}
		}
	};

	public Gacha.Banner banner(){
		return display[ carousel.page() ];
	}

	private void refreshTexts(){
		Gacha.Banner b = carousel == null ? display[0] : banner();

		boolean edge = Gacha.edge();
		if (edge) rates.text( Messages.get( this, "rates_edge", Gacha.pct( Gacha.rate6() ), Gacha.pct( Gacha.rate5( chips ) ), Gacha.pct( Gacha.rate3( chips ) ) ) );
		else rates.text( Messages.get( this, Gacha.master() ? "rates_master" : "rates" ) );

		int to5 = Math.max( 1, LuckyChips.pity5Cap( Dungeon.hero ) - chips.pity5 );
		int to4 = Math.max( 1, Gacha.PITY_4 - chips.pity4 );
		String p = edge ? Messages.get( this, "pity_edge", to5, chips.threes ) : Messages.get( this, "pity", to5, to4 );
		//둘째 줄: 픽업 확정이면 그 알림, 아니면 이 배너의 5성 나뉨 (줄 수가 같아 창 높이가 흔들리지 않음)
		if (b.pickup() && chips.guaranteed[ b.ordinal() ]){
			p += "\n" + Messages.get( this, "guaranteed" );
		} else {
			p += "\n" + Messages.get( this, "note_" + b.name().toLowerCase( java.util.Locale.ENGLISH ) );
		}
		pity.text( p );

		progress.text( Messages.get( this, "progress", chips.kills, LuckyChips.killsPerChip( Dungeon.hero ),
				chips.champs, LuckyChips.CHAMPS_PER_CHIP ) );

		chipText.text( Integer.toString( chips.chips ) );
		chipText.hardlight( chips.chips > 0 ? 0xFFE080 : 0xAAAAAA );
	}

	//배너를 넘기거나 칩이 바뀌면 다시 그림
	public void refresh(){
		if (carousel == null) return;
		refreshTexts();
		int h = (int) Math.ceil( layoutBottom( pityY ) );
		if (h != height){
			resize( width, h );
			placeCarousel();
		}
		float top = 1;
		chipText.setPos( width - chipText.width(), top + 1 );
		chipIcon.x = chipText.left() - chipIcon.width() - 2;
		chipIcon.y = top + (chipText.height() - chipIcon.height()) / 2f + 1;
		PixelScene.align( chipIcon );
		layoutDots();

		boolean ready = Dungeon.hero.ready && Dungeon.hero.isAlive();
		btnOne.enable( ready && chips.chips >= 1 );
		btnTen.enable( ready && chips.chips >= 10 );
		shownChips = chips.chips;
		shownReady = ready;
	}

	@Override
	public void update() {
		super.update();
		boolean ready = Dungeon.hero.ready && Dungeon.hero.isAlive();
		if (shownChips != chips.chips || shownReady != ready){
			refresh();
		}
	}

	private void pull( int count ){
		if (!chips.canPull( count )) return;
		Gacha.Banner b = banner();
		ArrayList<Gacha.Result> results = chips.pull( b, count );
		if (results == null) return;
		refresh();
		GameScene.show( new WndGachaReveal( this, b, results ) );
	}

	//결과 창의 '한 번 더'
	public void pullAgain( int count ){
		pull( count );
	}

	// ---- 배너 한 장 ----

	private static class BannerPage extends Component {

		private final Gacha.Banner banner;
		private final int viewW;

		private Image art;
		private Image ribbon;
		private RenderedTextBlock tag;
		private ColorBlock shade;
		private RenderedTextBlock name;
		private RenderedTextBlock sub;
		private final ArrayList<ItemSprite> featured = new ArrayList<>();
		private final ArrayList<Float> baseY = new ArrayList<>();
		private Image halo;
		private float time;

		BannerPage( Gacha.Banner banner, int viewW ){
			super();
			this.banner = banner;
			this.viewW = viewW;
			build();
		}

		private void build(){
			art = GachaArt.banner( banner.art(), viewW );
			add( art );

			halo = GachaArt.halo();
			switch (banner){
				case AUCTION: halo.hardlight( 0x9CF0FF ); break;
				case STORM:   halo.hardlight( Gacha.master() ? 0xFF8090 : 0xA8C8FF ); break;
				case STEAM:   halo.hardlight( Gacha.master() ? 0x90F0E0 : 0xFFC890 ); break;
				case LIBRARY: halo.hardlight( Gacha.master() ? 0xC8A0FF : 0xFFD8A0 ); break;
				case ALIEN:   halo.hardlight( Gacha.master() ? 0xFF90E0 : 0x90FFB0 ); break;
				default:      halo.hardlight( Gacha.master() && banner == Gacha.Banner.CASINO ? 0xD8B0FF : 0xFFE08A ); break;
			}
			halo.alpha( 0.55f );
			halo.origin.set( halo.width / 2f, halo.height / 2f );
			add( halo );

			//글 뒤를 살짝 어둡게
			shade = new ColorBlock( 1, 1, 0xFF000000 );
			shade.alpha( 0.35f );
			add( shade );

			ribbon = GachaArt.ribbon( banner.art() );
			add( ribbon );
			tag = PixelScene.renderTextBlock( banner.tag(), 6 );
			tag.hardlight( 0xFFFFFF );
			add( tag );

			name = PixelScene.renderTextBlock( banner.title(), 9 );
			name.hardlight( 0xFFE9A8 );
			add( name );

			sub = PixelScene.renderTextBlock( subText(), 6 );
			add( sub );

			for (Item it : showcase()){
				ItemSprite s = new ItemSprite( it );
				add( s );
				featured.add( s );
			}
		}

		private String subText(){
			switch (banner){
				case CASINO: case STORM: case STEAM: case LIBRARY: case ALIEN: {
					Item it = Gacha.showGear( Gacha.featuredGear( banner ) );
					return Messages.get( WndGacha.class, "sub_casino", it.name() );
				}
				case AUCTION: {
					Class<? extends Artifact> a = Gacha.featuredArtifact();
					if (a == null) return Messages.get( WndGacha.class, "sub_auction_empty" );
					Item it = Reflection.newInstance( a );
					return Messages.get( WndGacha.class, "sub_auction", it.name() );
				}
				case TABLE: default:
					return Messages.get( WndGacha.class, "sub_table" );
			}
		}

		//배너에 크게 띄울 아이템
		private ArrayList<Item> showcase(){
			ArrayList<Item> list = new ArrayList<>();
			switch (banner){
				case CASINO: case STORM: case STEAM: case LIBRARY: case ALIEN:
					list.add( Gacha.showGear( Gacha.featuredGear( banner ) ) );
					break;
				case AUCTION: {
					Class<? extends Artifact> a = Gacha.featuredArtifact();
					if (a != null) list.add( Reflection.newInstance( a ) );
					break;
				}
				case TABLE: default:
					//상시 배너: 이번 지역의 장비 픽업 셋을 부채꼴로
					LuckyChips lc = Dungeon.hero == null ? null : Dungeon.hero.buff( LuckyChips.class );
					for (Gacha.Banner g : (lc != null ? lc.display() : Gacha.Banner.values())){
						if (g.gearPickup()) list.add( Gacha.showGear( Gacha.featuredGear( g ) ) );
					}
					break;
			}
			return list;
		}

		@Override
		protected void layout() {
			art.x = x;
			art.y = y;

			//그림 속 픽업 자리 (그림 기준 x=114, y=40). 좁은 창에서는 오른쪽 끝에 잘리지 않게 당김
			float ox = x + 114 - (GachaArt.ART_W - viewW) / 2f;
			ox = Math.min( ox, x + viewW - (featured.size() > 1 ? 37 : 27) );
			float oy = y + 40;

			ribbon.x = x + 4;
			ribbon.y = y + 4;
			tag.setPos( ribbon.x + (ribbon.width() - tag.width()) / 2f, ribbon.y + (ribbon.height() - tag.height()) / 2f );
			PixelScene.align( tag );

			//글은 왼쪽 화살표(x 3~14)를 피해 안쪽에서 시작
			float tx = x + 17;
			int textW = (int) Math.max( 40, ox - (featured.size() > 1 ? 40 : 26) - tx );
			name.maxWidth( textW );
			sub.maxWidth( textW );
			name.setPos( tx, ribbon.y + ribbon.height() + 4 );
			sub.setPos( tx, name.bottom() + 3 );
			shade.x = tx - 3;
			shade.y = name.top() - 2;
			shade.size( Math.max( name.width(), sub.width() ) + 6, sub.bottom() - name.top() + 4 );

			if (featured.size() == 1){
				ItemSprite s = featured.get( 0 );
				s.scale.set( 3f );
				s.x = ox - s.width() / 2f;
				s.y = oy - s.height() / 2f;
				baseY.clear();
				baseY.add( s.y );
				halo.x = ox - halo.width / 2f;
				halo.y = oy - halo.height / 2f;
				halo.visible = true;
			} else if (!featured.isEmpty()){
				//상시 배너: 세 개를 부채꼴로
				baseY.clear();
				for (int i = 0; i < featured.size(); i++){
					ItemSprite s = featured.get( i );
					s.scale.set( 2f );
					float dx = (i - (featured.size() - 1) / 2f) * 18f;
					float dy = Math.abs( i - (featured.size() - 1) / 2f ) * 6f;
					s.x = ox + dx - s.width() / 2f;
					s.y = oy + dy - s.height() / 2f;
					baseY.add( s.y );
				}
				halo.x = ox - halo.width / 2f;
				halo.y = oy - halo.height / 2f;
				halo.visible = true;
			} else {
				halo.visible = false;
			}
		}

		@Override
		public void update() {
			super.update();
			time += Game.elapsed;
			//픽업 아이템이 천천히 떠다니고, 뒤의 빛이 숨 쉬듯 커졌다 작아짐
			for (int i = 0; i < featured.size() && i < baseY.size(); i++){
				ItemSprite s = featured.get( i );
				s.y = baseY.get( i ) + (float) Math.sin( time * 2.2f + i * 1.3f ) * 1.5f;
			}
			float k = 1f + 0.06f * (float) Math.sin( time * 1.6f );
			halo.scale.set( k );
			halo.alpha( 0.45f + 0.15f * (float) Math.sin( time * 1.6f ) );
		}
	}
}
