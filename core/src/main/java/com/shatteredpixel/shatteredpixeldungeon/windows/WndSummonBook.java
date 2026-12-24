/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 『이차원 소환서』 창 (12-22 밤 다시 짬 — 남빛 소환사 창)
 *  - 머리: 이름·마릿수, 나와 있는 수·능력치
 *  - 별 거르개: 전체 / 5 4 3 2 1성
 *  - 도감 칸: 별(왼쪽 위)·레벨(오른쪽 아래), 아래 줄은 별 등급 빛깔. 체력 줄은 다쳤을 때만. 나와 있으면 밝은 테, 쉬는 중이면 흐리게
 *  - 시공의 결정 보관함 네 칸 (누르면 합치기), 소환(주문서를 원하는 장수만큼)·역소환, 쪽 넘기기
 *  - 칸을 누르면 그 소환수의 창(WndTamer.WndPartner)
 */

package com.shatteredpixel.shatteredpixeldungeon.windows;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.TamerPartner;
import com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule;
import com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonScroll;
import com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonTome;
import com.shatteredpixel.shatteredpixeldungeon.items.summoner.Summoning;
import com.shatteredpixel.shatteredpixeldungeon.items.summoner.TimeCrystal;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.Button;
import com.shatteredpixel.shatteredpixeldungeon.ui.IconButton;
import com.shatteredpixel.shatteredpixeldungeon.ui.Icons;
import com.shatteredpixel.shatteredpixeldungeon.ui.RedButton;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.SummonPane;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.watabou.noosa.BitmapText;
import com.watabou.noosa.ColorBlock;
import com.watabou.noosa.Image;

import java.util.ArrayList;
import java.util.Collections;

public class WndSummonBook extends Window {

	private static final int CELL = 30;
	//별 등급 빛깔 (1~5성)
	public static final int[] STAR_COL = { 0xFF6A6A80, 0xFF8C8CA0, 0xFF54B070, 0xFF4C90E0, 0xFFA868E8, 0xFFF0B840 };
	//쪽·거르개 (창을 다시 열어도 그대로)
	private static int page = 0;
	private static int filter = 0;     //0 = 전체, 1~5 = 그 별만

	private final TamingCapsule cap;
	private final boolean land;

	public WndSummonBook( TamingCapsule cap ){
		super( 0, 0, SummonPane.windowChrome() );
		this.cap = cap;
		land = PixelScene.landscape();
		SummonTome t = SummonTome.held( Dungeon.hero );
		if (t != null) t.absorbCrystals( Dungeon.hero );
		build();
	}

	private int cols(){
		return land ? 8 : 4;
	}

	private int rows(){
		int fit = (int) ((PixelScene.uiCamera.height - (land ? 76 : 124)) / CELL);
		return Math.max( 2, Math.min( land ? 4 : 5, fit ) );
	}

	//나와 있는 소환수 먼저, 그다음 별이 높은 순·레벨이 높은 순
	private ArrayList<Mob> sorted(){
		return order( cap );
	}

	//지금 거르개에 맞는 소환수 (소환수 창에서 앞뒤로 넘길 때도 이 차례)
	static ArrayList<Mob> order( TamingCapsule cap ){
		ArrayList<Mob> active = TamerPartner.activePartners();
		ArrayList<Mob> rest = new ArrayList<>( cap.stored );
		Collections.sort( rest, new java.util.Comparator<Mob>(){
			@Override
			public int compare( Mob a, Mob b ){
				TamerPartner.Bond x = a.buff( TamerPartner.Bond.class ), y = b.buff( TamerPartner.Bond.class );
				int sa = x == null ? 0 : x.stars, sb = y == null ? 0 : y.stars;
				if (sa != sb) return sb - sa;
				int la = x == null ? 0 : x.level, lb = y == null ? 0 : y.level;
				return lb - la;
			}
		} );
		ArrayList<Mob> out = new ArrayList<>( active );
		out.addAll( rest );
		if (filter > 0){
			for (Mob m : new ArrayList<>( out )) if (Summoning.stars( m ) != filter) out.remove( m );
		}
		return out;
	}

	private void build(){
		int cols = cols(), rows = rows(), per = cols * rows;
		final int W = cols * CELL;
		ArrayList<Mob> active = TamerPartner.activePartners();
		if (filter > 0 && countOf( filter ) == 0) filter = 0;
		ArrayList<Mob> list = sorted();
		int pages = Math.max( 1, (list.size() + per - 1) / per );
		page = Math.max( 0, Math.min( pages - 1, page ) );

		// ── 머리
		ItemSprite icon = new ItemSprite( cap );
		icon.x = 0; icon.y = 0;
		add( icon );
		RenderedTextBlock title = PixelScene.renderTextBlock( Messages.get( this, "title" ), 9 );
		title.hardlight( TITLE_COLOR );
		title.setPos( 18, 0 );
		add( title );
		RenderedTextBlock info = PixelScene.renderTextBlock( Messages.get( this, "info", active.size(), TamerPartner.maxOut(),
				Math.round( (TamingCapsule.powerBonus() - 1f) * 100 ) ), 6 );
		info.hardlight( 0xB8C4F0 );
		info.setPos( 18, 10 );
		add( info );
		RenderedTextBlock cnt = PixelScene.renderTextBlock( Messages.get( WndTamer.class, "vault_count", cap.stored.size() + active.size() ), 7 );
		cnt.setPos( W - cnt.width(), land ? 10 : 1 );
		add( cnt );
		if (land) pager( W - 62, -2, 62, pages );
		float y = 19;

		// ── 별 거르개
		int[] order = { 0, 5, 4, 3, 2, 1 };
		float cw = (W - 5) / 6f;
		for (int i = 0; i < 6; i++){
			Chip c = new Chip( order[i] );
			c.setRect( i * (cw + 1), y, cw, 12 );
			add( c );
		}
		y += 14;

		// ── 도감
		ColorBlock frame = new ColorBlock( W + 2, rows * CELL + 2, 0xFF0A0818 );
		frame.x = -1; frame.y = y - 1;
		add( frame );
		for (int i = 0; i < per; i++){
			int cx = i % cols, cy = i / cols;
			int idx = page * per + i;
			Mob m = idx < list.size() ? list.get( idx ) : null;
			Cell c = new Cell( m, (cx + cy) % 2 == 0, m != null && active.contains( m ) );
			c.setRect( cx * CELL, y + cy * CELL, CELL, CELL );
			add( c );
		}
		if (list.isEmpty()){
			RenderedTextBlock empty = PixelScene.renderTextBlock( Messages.get( WndTamer.class, "vault_empty" ), 6 );
			empty.maxWidth( W - 12 );
			empty.hardlight( 0xAAAACC );
			empty.setPos( 6, y + 8 );
			add( empty );
		}
		y += rows * CELL + 4;

		// ── 시공의 결정 보관함
		float cryW = land ? W / 2f - 2 : W;
		float sw = (cryW - 3) / 4f;
		for (int st = 1; st <= TimeCrystal.MAX_STARS; st++){
			Crystal c = new Crystal( st );
			c.setRect( (st - 1) * (sw + 1), y, sw, 18 );
			add( c );
		}
		float bx = 0, bw = W;
		if (land){ bx = W / 2f + 1; bw = W - bx; } else y += 20;

		// ── 소환 · 역소환
		final SummonScroll scroll = Dungeon.hero.belongings.getItem( SummonScroll.class );
		RedButton call = new RedButton( Messages.get( this, "summon", scroll == null ? 0 : scroll.quantity() ), 7 ){
			@Override
			protected void onClick(){
				WndSummonBook.this.hide();
				GameScene.show( new WndSummonCount( scroll, cap ) );
			}
		};
		call.textColor( TITLE_COLOR );
		call.enable( scroll != null );
		call.setRect( bx, y, bw * 0.58f - 1, land ? 18 : 16 );
		add( call );
		RedButton bulk = new RedButton( Messages.get( this, "unsummon" ), 7 ){
			@Override
			protected void onClick(){
				bulkUnsummon();
			}
		};
		bulk.textColor( 0xA0C8FF );
		bulk.enable( !cap.stored.isEmpty() );
		bulk.setRect( call.right() + 2, y, bx + bw - call.right() - 2, land ? 18 : 16 );
		add( bulk );
		y = bulk.bottom();

		if (!land){
			pager( 0, y + 1, W, pages );
			y += 15;
		}
		resize( W, (int) Math.ceil( y ) );
	}

	//쪽 넘기기
	private void pager( float px, float py, float w, int pages ){
		IconButton prev = new IconButton( Icons.LEFTARROW.get() ){
			@Override
			protected void onClick(){
				turn( -1 );
			}
		};
		prev.setRect( px, py, 20, 14 );
		prev.enable( page > 0 );
		if (page <= 0) prev.icon().alpha( 0.25f );
		add( prev );
		IconButton next = new IconButton( Icons.RIGHTARROW.get() ){
			@Override
			protected void onClick(){
				turn( 1 );
			}
		};
		next.setRect( px + w - 20, py, 20, 14 );
		next.enable( page < pages - 1 );
		if (page >= pages - 1) next.icon().alpha( 0.25f );
		add( next );
		RenderedTextBlock pg = PixelScene.renderTextBlock( Messages.get( WndSummonBook.class, "page", page + 1, pages ), 7 );
		pg.setPos( px + (w - pg.width()) / 2f, py + (14 - pg.height()) / 2f );
		PixelScene.align( pg );
		add( pg );
	}

	private int countOf( int stars ){
		int n = 0;
		for (Mob m : cap.partners()) if (Summoning.stars( m ) == stars) n++;
		return n;
	}

	private void reopen(){
		hide();
		GameScene.show( new WndSummonBook( cap ) );
	}

	//별 거르개 단추 하나
	private class Chip extends Button {
		final int st;
		ColorBlock bg, line;
		RenderedTextBlock txt;
		Image star;
		Chip( int st ){
			super();
			this.st = st;
			boolean on = filter == st;
			boolean any = st == 0 || countOf( st ) > 0;
			bg = new ColorBlock( 1, 1, on ? 0xFF4A4698 : 0xFF1C1A38 ); add( bg );
			line = new ColorBlock( 1, 1, st == 0 ? 0xFFB0C4F6 : STAR_COL[st] ); add( line );
			txt = PixelScene.renderTextBlock( st == 0 ? Messages.get( WndSummonBook.class, "all" ) : Integer.toString( st ), 6 );
			if (!any) txt.alpha( 0.35f );
			add( txt );
			if (st > 0){
				star = SummonPane.star();
				if (!any) star.alpha( 0.35f );
				add( star );
			}
		}
		@Override
		protected void layout(){
			super.layout();
			if (bg == null) return;
			bg.x = x; bg.y = y; bg.size( width, height );
			line.x = x; line.y = y + height - 1; line.size( width, 1 );
			float w = txt.width() + (star == null ? 0 : 6);
			txt.setPos( x + (width - w) / 2f, y + (height - 1 - txt.height()) / 2f );
			PixelScene.align( txt );
			if (star != null){ star.x = txt.right() + 1; star.y = y + 3; PixelScene.align( star ); }
		}
		@Override
		protected void onClick(){
			if (filter == st || (st > 0 && countOf( st ) == 0)) return;
			filter = st;
			page = 0;
			reopen();
		}
	}

	//시공의 결정 한 칸
	private class Crystal extends Button {
		final int st, n;
		ColorBlock bg, line;
		ItemSprite icon;
		RenderedTextBlock txt;
		Crystal( int st ){
			super();
			this.st = st;
			n = TimeCrystal.count( Dungeon.hero, st );
			bg = new ColorBlock( 1, 1, 0xFF1C1A38 ); add( bg );
			line = new ColorBlock( 1, 1, STAR_COL[st] ); add( line );
			icon = new ItemSprite( new TimeCrystal( st ) ); add( icon );
			txt = PixelScene.renderTextBlock( Integer.toString( n ), 6 ); add( txt );
			if (n == 0){ icon.alpha( 0.3f ); txt.alpha( 0.4f ); }
			else if (canMerge()) txt.hardlight( 0x9CF0A0 );
		}
		boolean canMerge(){
			return st < TimeCrystal.MAX_STARS && n >= TimeCrystal.mergeCost( st );
		}
		@Override
		protected void layout(){
			super.layout();
			if (bg == null) return;
			bg.x = x; bg.y = y; bg.size( width, height );
			line.x = x; line.y = y + height - 1; line.size( width, 1 );
			icon.x = x + 1; icon.y = y + 1;
			PixelScene.align( icon );
			txt.setPos( x + 16 + (width - 16 - txt.width()) / 2f - 1, y + (height - txt.height()) / 2f );
			PixelScene.align( txt );
		}
		@Override
		protected void onPointerDown(){ bg.brightness( 1.5f ); }
		@Override
		protected void onPointerUp(){ bg.resetColor(); }
		@Override
		protected void onClick(){
			if (canMerge()){
				WndSummonBook.this.hide();
				GameScene.show( new WndCrystalMerge( st, cap ) );
			} else {
				GameScene.show( new WndTitledMessage( new ItemSprite( new TimeCrystal( st ) ), Messages.titleCase( new TimeCrystal( st ).name() ) + " x" + n, new TimeCrystal( st ).desc() ) );
			}
		}
	}

	private ArrayList<Mob> upTo( int stars ){
		ArrayList<Mob> out = new ArrayList<>();
		for (Mob m : cap.stored){
			int s = Summoning.stars( m );
			if (s >= 1 && s <= stars && Summoning.canUnsummon( m )) out.add( m );
		}
		return out;
	}

	private void bulkUnsummon(){
		final int max = Summoning.UNSUMMON_MAX;
		String[] opts = new String[max + 1];
		for (int s = 1; s <= max; s++) opts[s - 1] = Messages.get( WndSummonBook.class, "upto", s, upTo( s ).size() );
		opts[max] = Messages.get( WndTamer.class, "release_no" );
		GameScene.show( new WndOptions( Messages.get( WndSummonBook.class, "unsummon" ),
				Messages.get( WndSummonBook.class, "unsummon_desc" ), opts ){
			@Override
			protected boolean enabled( int i ){
				return i >= max || !upTo( i + 1 ).isEmpty();
			}
			@Override
			protected void onSelect( final int i ){
				if (i < 0 || i >= max) return;
				final ArrayList<Mob> list = upTo( i + 1 );
				GameScene.show( new WndOptions( Messages.get( WndSummonBook.class, "unsummon" ),
						Messages.get( WndSummonBook.class, "unsummon_confirm", i + 1, list.size() ),
						Messages.get( WndTamer.class, "unsummon_yes" ), Messages.get( WndTamer.class, "release_no" ) ){
					@Override
					protected void onSelect( int j ){
						if (j == 0){
							WndSummonBook.this.hide();
							Summoning.unsummon( cap, Dungeon.hero, list );
							GameScene.show( new WndSummonBook( cap ) );
						}
					}
				} );
			}
		} );
	}

	private void turn( int d ){
		page += d;
		reopen();
	}

	//체스판 칸 하나
	private class Cell extends Button {
		final Mob m;
		final boolean light, out;
		ColorBlock bg;
		CharSprite spr;
		boolean built = false;

		Cell( Mob m, boolean light, boolean out ){
			super();
			this.m = m; this.light = light; this.out = out;
			bg = new ColorBlock( 1, 1, light ? 0xFF2C2A50 : 0xFF232142 );
			add( bg );
		}

		@Override
		protected void layout(){
			super.layout();
			bg.x = x; bg.y = y; bg.size( width, height );
			if (built || m == null) return;
			built = true;
			TamerPartner.Bond b = m.buff( TamerPartner.Bond.class );
			int st = b == null ? 1 : Math.max( 1, Math.min( 5, b.stars ) );
			//별 등급 빛깔 줄 (맨 아래)
			add( block( x + 1, y + height - 2, width - 2, 1, STAR_COL[st] ) );
			//그림 (칸 가운데, 별과 겹치지 않게)
			spr = WndTamer.portrait( m, CELL - 8 );
			spr.x = x + (width - spr.width * spr.scale.x) / 2f;
			spr.y = y + height - 4 - spr.height * spr.scale.y;
			PixelScene.align( spr );
			if (!out && !cap.canSummon( m )) spr.alpha( 0.4f );
			add( spr );
			//나와 있으면 밝은 테
			if (out){
				int g = 0xFF9CF0A0;
				add( block( x, y, width, 1, g ) ); add( block( x, y + height - 1, width, 1, g ) );
				add( block( x, y + 1, 1, height - 2, g ) ); add( block( x + width - 1, y + 1, 1, height - 2, g ) );
			}
			//별 (왼쪽 위)
			for (int k = 0; k < st; k++){
				Image s = SummonPane.star();
				s.x = x + 2 + k * 4; s.y = y + 1;
				PixelScene.align( s );
				add( s );
			}
			//레벨 (오른쪽 아래)
			BitmapText lv = new BitmapText( Integer.toString( b == null ? 1 : b.level ), PixelScene.pixelFont );
			lv.measure();
			lv.hardlight( 0xE0E8FF );
			lv.x = x + width - lv.width() - 2;
			lv.y = y + height - lv.baseLine() - 3;
			PixelScene.align( lv );
			add( lv );
			//체력 줄 (다쳤을 때만)
			float hr = m.HT <= 0 ? 0 : Math.max( 0, Math.min( 1, m.HP / (float) m.HT ) );
			if (hr < 1f){
				add( block( x + 2, y + height - 4, width - 14, 1, 0xFF3A1010 ) );
				if (hr > 0) add( block( x + 2, y + height - 4, Math.max( 1, (width - 14) * hr ), 1, 0xFF000000 | WndTamer.hpColor( hr ) ) );
			}
		}

		private ColorBlock block( float bx, float by, float w, float h, int col ){
			ColorBlock c = new ColorBlock( w, h, col ); c.x = bx; c.y = by; return c;
		}

		@Override
		protected void onPointerDown(){
			super.onPointerDown();
			if (m != null) bg.brightness( 1.4f );
		}

		@Override
		protected void onPointerUp(){
			super.onPointerUp();
			bg.brightness( 1f );
		}

		@Override
		protected void onClick(){
			if (m == null) return;
			hide();
			GameScene.show( new WndTamer.WndPartner( cap, m ) );
		}
	}
}
