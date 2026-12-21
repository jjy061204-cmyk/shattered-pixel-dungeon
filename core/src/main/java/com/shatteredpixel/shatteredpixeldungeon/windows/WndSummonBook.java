/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 소환사의 '소환수 책' 창: 소환수를 도감처럼 네모 칸에 체스판 무늬로 늘어놓고 쪽을 넘겨 봄
 *  - 칸마다 소환수 그림, 왼쪽 위 별(1~5), 오른쪽 아래 레벨, 아래 체력 줄. 나와 있는 소환수는 초록 테, 쉬는 중이면 흐리게
 *  - 칸을 누르면 그 소환수의 창(WndTamer.WndPartner)
 */

package com.shatteredpixel.shatteredpixeldungeon.windows;

import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.TamerPartner;
import com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.Button;
import com.shatteredpixel.shatteredpixeldungeon.ui.IconButton;
import com.shatteredpixel.shatteredpixeldungeon.ui.Icons;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.watabou.noosa.BitmapText;
import com.watabou.noosa.ColorBlock;

import java.util.ArrayList;
import java.util.Collections;

public class WndSummonBook extends Window {

	private static final int CELL = 30;
	//쪽 (창을 다시 열어도 그 쪽을 보여 줌)
	private static int page = 0;

	private final TamingCapsule cap;

	public WndSummonBook( TamingCapsule cap ){
		super();
		this.cap = cap;
		build();
	}

	private int cols(){
		return PixelScene.landscape() ? 6 : 4;
	}

	private int rows(){
		int fit = (int) ((PixelScene.uiCamera.height - 96) / CELL);
		return Math.max( 2, Math.min( PixelScene.landscape() ? 3 : 5, fit ) );
	}

	//나와 있는 소환수 먼저, 그다음 별이 높은 순·레벨이 높은 순
	private ArrayList<Mob> sorted(){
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
		return out;
	}

	private void build(){
		int cols = cols(), rows = rows(), per = cols * rows;
		int W = cols * CELL;
		ArrayList<Mob> list = sorted();
		int pages = Math.max( 1, (list.size() + per - 1) / per );
		page = Math.max( 0, Math.min( pages - 1, page ) );

		IconTitle title = new IconTitle( new ItemSprite( cap ), Messages.titleCase( cap.name() ) + "  "
				+ Messages.get( WndTamer.class, "vault_count", list.size() ) );
		title.setRect( 0, 0, W, 0 );
		add( title );
		float y = title.bottom() + 2;

		RenderedTextBlock info = PixelScene.renderTextBlock( Messages.get( WndTamer.class, "vault_info",
				Math.round( (TamingCapsule.powerBonus() - 1f) * 100 ) ), 6 );
		info.maxWidth( W );
		info.setPos( 0, y );
		add( info );
		y = info.bottom() + 3;

		//판 바닥 (어두운 테)
		ColorBlock frame = new ColorBlock( W + 2, rows * CELL + 2, 0xFF141018 );
		frame.x = -1; frame.y = y - 1;
		add( frame );

		ArrayList<Mob> active = TamerPartner.activePartners();
		for (int i = 0; i < per; i++){
			int cx = i % cols, cy = i / cols;
			int idx = page * per + i;
			Mob m = idx < list.size() ? list.get( idx ) : null;
			Cell c = new Cell( m, (cx + cy) % 2 == 0, m != null && active.contains( m ) );
			c.setRect( cx * CELL, y + cy * CELL, CELL, CELL );
			add( c );
		}
		y += rows * CELL + 3;

		if (list.isEmpty()){
			RenderedTextBlock empty = PixelScene.renderTextBlock( Messages.get( WndTamer.class, "vault_empty" ), 6 );
			empty.maxWidth( W );
			empty.hardlight( 0xAAAAAA );
			empty.setPos( 0, y );
			add( empty );
			y = empty.bottom() + 3;
		}

		//4성 이하 소환수 한꺼번에 역소환 (나와 있는 소환수는 빼고)
		com.shatteredpixel.shatteredpixeldungeon.ui.RedButton bulk = new com.shatteredpixel.shatteredpixeldungeon.ui.RedButton(
				Messages.get( WndSummonBook.class, "unsummon" ), 7 ){
			@Override
			protected void onClick(){
				bulkUnsummon();
			}
		};
		bulk.textColor( 0xA0C8FF );
		bulk.setRect( 0, y, W, 16 );
		bulk.enable( !cap.stored.isEmpty() );
		add( bulk );
		y += 18;

		//쪽 넘기기
		IconButton prev = new IconButton( Icons.LEFTARROW.get() ){
			@Override
			protected void onClick(){
				turn( -1 );
			}
		};
		prev.setRect( 0, y, 20, 16 );
		prev.enable( page > 0 );
		if (page <= 0) prev.icon().alpha( 0.3f );
		add( prev );
		IconButton next = new IconButton( Icons.RIGHTARROW.get() ){
			@Override
			protected void onClick(){
				turn( 1 );
			}
		};
		next.setRect( W - 20, y, 20, 16 );
		next.enable( page < pages - 1 );
		if (page >= pages - 1) next.icon().alpha( 0.3f );
		add( next );
		RenderedTextBlock pg = PixelScene.renderTextBlock( Messages.get( WndSummonBook.class, "page", page + 1, pages ), 7 );
		pg.setPos( (W - pg.width()) / 2f, y + (16 - pg.height()) / 2f );
		add( pg );
		y += 16;

		resize( W, (int) y + 1 );
	}

	private ArrayList<Mob> upTo( int stars ){
		ArrayList<Mob> out = new ArrayList<>();
		for (Mob m : cap.stored){
			int s = com.shatteredpixel.shatteredpixeldungeon.items.summoner.Summoning.stars( m );
			if (s >= 1 && s <= stars && com.shatteredpixel.shatteredpixeldungeon.items.summoner.Summoning.canUnsummon( m )) out.add( m );
		}
		return out;
	}

	private void bulkUnsummon(){
		final int max = com.shatteredpixel.shatteredpixeldungeon.items.summoner.Summoning.UNSUMMON_MAX;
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
							com.shatteredpixel.shatteredpixeldungeon.items.summoner.Summoning.unsummon( cap, com.shatteredpixel.shatteredpixeldungeon.Dungeon.hero, list );
							GameScene.show( new WndSummonBook( cap ) );
						}
					}
				} );
			}
		} );
	}

	private void turn( int d ){
		page += d;
		hide();
		GameScene.show( new WndSummonBook( cap ) );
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
			bg = new ColorBlock( 1, 1, light ? 0xFF3A3442 : 0xFF2A2531 );
			add( bg );
		}

		@Override
		protected void layout(){
			super.layout();
			bg.x = x; bg.y = y; bg.size( width, height );
			if (built || m == null) return;
			built = true;
			TamerPartner.Bond b = m.buff( TamerPartner.Bond.class );
			//그림 (도감처럼 칸 가운데, 칸에 맞게 줄임)
			spr = WndTamer.portrait( m, CELL - 6 );
			spr.x = x + (width - spr.width * spr.scale.x) / 2f;
			spr.y = y + height - 4 - spr.height * spr.scale.y;
			PixelScene.align( spr );
			if (!out && !cap.canSummon( m )) spr.alpha( 0.45f );
			add( spr );
			//나와 있으면 초록 테
			if (out){
				int g = 0xFF60D060;
				add( block( x, y, width, 1, g ) ); add( block( x, y + height - 1, width, 1, g ) );
				add( block( x, y, 1, height, g ) ); add( block( x + width - 1, y, 1, height, g ) );
			}
			//별 (왼쪽 위, 작은 금빛 별)
			int st = b == null ? 1 : Math.max( 1, b.stars );
			for (int k = 0; k < st; k++){
				float sx = x + 2 + k * 4, sy = y + 2;
				add( block( sx + 1, sy, 1, 3, 0xFFFFD84A ) );
				add( block( sx, sy + 1, 3, 1, 0xFFFFD84A ) );
				add( block( sx + 1, sy + 1, 1, 1, 0xFFFFF4C0 ) );
			}
			//레벨 (오른쪽 아래)
			BitmapText lv = new BitmapText( Integer.toString( b == null ? 1 : b.level ), PixelScene.pixelFont );
			lv.measure();
			lv.hardlight( 0xFFFFFF );
			lv.x = x + width - lv.width() - 2;
			lv.y = y + height - lv.baseLine() - 3;
			PixelScene.align( lv );
			add( lv );
			//체력 줄 (맨 아래)
			float hr = m.HT <= 0 ? 0 : Math.max( 0, Math.min( 1, m.HP / (float) m.HT ) );
			add( block( x + 2, y + height - 2, width - 4, 1, 0xFF3A1010 ) );
			if (hr > 0) add( block( x + 2, y + height - 2, Math.max( 1, (width - 4) * hr ), 1, 0xFF000000 | WndTamer.hpColor( hr ) ) );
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
