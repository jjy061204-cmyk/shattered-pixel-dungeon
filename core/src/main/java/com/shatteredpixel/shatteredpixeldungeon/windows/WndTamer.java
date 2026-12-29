/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 테이머 전용 창
 *  - 캡슐 창(WndTamer): 동료마다 한 줄 — 몬스터 그림 · 이름 · 레벨 · 체력/경험치 막대 · 기술 아이콘 · 상태(동행/쉬는 중)
 *  - 동료 창(WndPartner): 그림·상태 · 체력/경험치 막대 · 능력치 네 칸 · 기술 칸(그림+이름) · 꺼내기 · 고유기 · 승급/진화/역소환 (놓아주기는 테이머만)
 *  - 기술 창(WndTeach): 가르칠 수 있는 기술 목록(아이콘 · 배울 레벨 · 훈련 점수)
 */

package com.shatteredpixel.shatteredpixeldungeon.windows;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.TamerPartner;
import com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIcon;
import com.shatteredpixel.shatteredpixeldungeon.ui.Button;
import com.shatteredpixel.shatteredpixeldungeon.ui.IconButton;
import com.shatteredpixel.shatteredpixeldungeon.ui.Icons;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.ui.RedButton;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.watabou.noosa.ColorBlock;
import com.watabou.noosa.Group;
import com.watabou.noosa.Image;
import com.watabou.utils.Random;

import com.watabou.noosa.ui.Component;

import java.util.ArrayList;

public class WndTamer extends Window {

	//캡슐(테이머)은 목록 창, 소환사의 소환수 책은 도감처럼 칸을 늘어놓은 창
	public static Window open( TamingCapsule cap ){
		if (cap instanceof com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonVault) return new WndSummonBook( cap );
		return new WndTamer( cap );
	}

	private static int width(){
		return PixelScene.landscape() ? 150 : 124;
	}

	// ───────────────────────── 공용: 막대·그림·기술 아이콘 ─────────────────────────

	static void bar( Group g, float x, float y, float w, float h, float ratio, int fg, int bg ){
		ColorBlock b = new ColorBlock( w, h, 0xFF000000 | bg ); b.x = x; b.y = y; g.add( b );
		ratio = Math.max( 0, Math.min( 1, ratio ) );
		if (ratio > 0){
			ColorBlock f = new ColorBlock( Math.max( 1, w * ratio ), h, 0xFF000000 | fg ); f.x = x; f.y = y; g.add( f );
			if (h >= 3){
				ColorBlock s = new ColorBlock( Math.max( 1, w * ratio ), 1, 0x55FFFFFF ); s.x = x; s.y = y; g.add( s );
			}
		}
	}

	public static int hpColor( float r ){
		return r > 0.5f ? 0x60D040 : r > 0.25f ? 0xE0B030 : 0xE04030;
	}

	public static CharSprite portrait( Mob m, float box ){
		CharSprite s = m.sprite();
		s.idle();
		float k = com.shatteredpixel.shatteredpixeldungeon.sprites.SummonSprite.fit( s, box );
		//진화형: 칸 둘레의 여백을 빼고 몸 크기에 맞춤
		if (s.getClass().getEnclosingClass() == com.shatteredpixel.shatteredpixeldungeon.sprites.EvolvedSprites.class){
			com.watabou.utils.RectF ink = s.inkBox();
			if (ink != null) k = Math.min( (box + 2) / ink.width(), (box + 2) / ink.height() );
		}
		if (com.shatteredpixel.shatteredpixeldungeon.sprites.SummonSprite.legendScale( s ) == 0) k = k >= 1 ? (float) Math.floor( k ) : k;
		s.scale.set( k );
		return s;
	}

	//고유 기술은 전용 아이콘(16x16 / 7x7), 나머지는 원작 버프 아이콘에 빛깔
	public static Image skillIcon( TamerPartner.Skill s, boolean large ){
		if (s.uicon >= 0){
			Image i = new Image( large ? "interfaces/partner_skills.png" : "interfaces/partner_skills_small.png" );
			int sz = large ? 16 : 8;
			i.frame( (s.uicon % 16) * sz, (s.uicon / 16) * sz, large ? 16 : 7, large ? 16 : 7 );
			return i;
		}
		BuffIcon i = new BuffIcon( s.icon(), large );
		i.hardlight( s.tint() );
		return i;
	}

	static int kindColor( TamerPartner.Kind k ){
		return k == TamerPartner.Kind.MELEE ? 0xFF9A7A : k == TamerPartner.Kind.RANGED ? 0xFFD27A : k == TamerPartner.Kind.MID ? 0x9AE8C0 : 0xC8A0FF;
	}

	static void showSkill( TamerPartner.Skill s, TamerPartner.Bond b, Mob m ){
		String txt = s.desc();
		if (!s.exclusive && m != null) txt += "\n\n" + Messages.get( WndTamer.class, "skill_need", TamerPartner.learnLevel( m, s ), TamerPartner.learnCost( m, s ) );
		if (s.unique) txt = "_" + Messages.get( WndTamer.class, "unique_tag" ) + "_\n" + txt;
		int max = TamerPartner.Bond.maxCooldown( s );
		if (b != null && max > 0){
			int cd = b.cooldown( s );
			txt += "\n" + (cd > 0 ? Messages.get( WndTamer.class, "skill_cd", cd ) : Messages.get( WndTamer.class, "skill_ready" ));
		}
		GameScene.show( new WndTitledMessage( skillIcon( s, true ), Messages.titleCase( s.title() ), txt ) );
	}

	// ───────────────────────── 캡슐 창 (동료 목록) ─────────────────────────

	public WndTamer( final TamingCapsule cap ){
		int W = width();
		boolean vault = cap instanceof com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonVault;
		IconTitle title = new IconTitle( new ItemSprite( cap ), Messages.titleCase( cap.name() ) + "  "
				+ (vault ? Messages.get( WndTamer.class, "vault_count", cap.count() ) : cap.count() + "/" + cap.slots()) );
		title.setRect( 0, 0, W, 0 );
		add( title );
		float y = title.bottom() + 3;

		RenderedTextBlock info = PixelScene.renderTextBlock( vault
				? Messages.get( WndTamer.class, "vault_info", Math.round( (TamingCapsule.powerBonus() - 1f) * 100 ) )
				: Messages.get( WndTamer.class, "capsule_info", cap.slots(), Math.round( (TamingCapsule.powerBonus() - 1f) * 100 ) ), 6 );
		info.maxWidth( W );
		info.setPos( 0, y );
		add( info );
		y = info.bottom() + 4;

		//동료 목록 (소환사 보관함은 끝이 없으니 길면 굴려 봄)
		ArrayList<Mob> ps = cap.partners();
		float need = (ps.isEmpty() ? 20 : 0) + ps.size() * (Row.H + 2) + (vault ? 0 : Math.max( 0, cap.slots() - ps.size() ) * 10);
		float maxList = Math.max( 60, PixelScene.uiCamera.height - 40 - y - 24 );
		boolean scroll = need > maxList;
		Component list = new Component();
		//굴리지 않을 때는 창 안의 자리에 바로 놓음 (줄은 처음 놓인 자리에서 그려짐)
		float base = scroll ? 0 : y;
		float ly = base;
		if (ps.isEmpty()){
			RenderedTextBlock empty = PixelScene.renderTextBlock( Messages.get( WndTamer.class, vault ? "vault_empty" : "empty" ), 6 );
			empty.maxWidth( W );
			empty.hardlight( 0xAAAAAA );
			empty.setPos( 0, ly );
			list.add( empty );
			ly = empty.bottom() + 4;
		}
		ArrayList<Mob> active = TamerPartner.activePartners();
		for (final Mob m : ps){
			Row r = new Row( cap, m, active.contains( m ) );
			r.setRect( 0, ly, W, Row.H );
			list.add( r );
			ly += Row.H + 2;
		}
		//빈 칸 (몇 칸 더 담을 수 있는지) — 보관함은 없음
		if (!vault){
			for (int i = ps.size(); i < cap.slots(); i++){
				ColorBlock e = new ColorBlock( W, 1, 0x33FFFFFF ); e.x = 0; e.y = ly + 4; list.add( e );
				RenderedTextBlock t = PixelScene.renderTextBlock( Messages.get( WndTamer.class, "slot_empty" ), 6 );
				t.hardlight( 0x666666 );
				t.setPos( (W - t.width()) / 2f, ly + 1 );
				list.add( t );
				ly += 10;
			}
		}
		list.setSize( W, ly - base );
		if (scroll){
			com.shatteredpixel.shatteredpixeldungeon.ui.ScrollPane sp = new com.shatteredpixel.shatteredpixeldungeon.ui.ScrollPane( list );
			add( sp );
			sp.setRect( 0, y, W, maxList );
			listPane = sp;
			y += maxList + 2;
		} else {
			add( list );
			y = ly;
		}

		if (TamingCapsule.anyRemnant() || TamingCapsule.anyWeakened()){
			RedButton cb = new RedButton( Messages.get( WndTamer.class, "capture" ) ){
				@Override
				protected void onClick(){
					hide();
					cap.execute( Dungeon.hero, TamingCapsule.AC_CAPTURE );
				}
			};
			cb.icon( new ItemSprite( cap ) );
			cb.setRect( 0, y + 2, W, 18 );
			add( cb );
			y = cb.bottom();
		}
		resize( W, (int) y + 2 );
	}

	private com.shatteredpixel.shatteredpixeldungeon.ui.ScrollPane listPane;

	@Override
	public void offset( int xOffset, int yOffset ){
		super.offset( xOffset, yOffset );
		if (listPane != null) listPane.setRect( listPane.left(), listPane.top(), listPane.width(), listPane.height() );
	}

	//동료 한 줄
	private class Row extends Button {
		static final int H = 26;
		final TamingCapsule cap; final Mob m; final boolean out;
		ColorBlock bg;

		Row( TamingCapsule cap, Mob m, boolean out ){
			super();
			this.cap = cap; this.m = m; this.out = out;
			TamerPartner.Bond b = m.buff( TamerPartner.Bond.class );
			bg = new ColorBlock( 1, 1, out ? 0xFF203A28 : 0xFF241E26 );
			add( bg );
			CharSprite s = portrait( m, 20 );
			add( s );
			RenderedTextBlock name = PixelScene.renderTextBlock( Messages.titleCase( m.name() ), 6 );
			name.hardlight( b != null && !b.stars().isEmpty() ? 0xFFD84A : 0xFFFFFF );
			add( name );
			TamerPartner.Kind kd = TamerPartner.kindOf( m );
			RenderedTextBlock lv = PixelScene.renderTextBlock( Messages.get( WndTamer.class, "lv", b == null ? 1 : b.level )
					+ " " + Messages.get( WndTamer.class, "kshort_" + kd.name().toLowerCase( java.util.Locale.ENGLISH ) )
					+ (b != null && b.stars > 0 ? " " + Messages.get( WndTamer.class, "stars", b.stars ) : ""), 6 );
			lv.hardlight( kindColor( kd ) );
			add( lv );
			String st = out ? Messages.get( WndTamer.class, "out" ) : (cap.canSummon( m ) ? Messages.get( WndTamer.class, cap instanceof com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonVault ? "vault_in" : "in" ) : Messages.get( WndTamer.class, "resting" ));
			RenderedTextBlock tag = PixelScene.renderTextBlock( st, 6 );
			tag.hardlight( out ? 0x80FF80 : cap.canSummon( m ) ? 0xCCCCCC : 0xFF9060 );
			add( tag );
			parts = new Object[]{ s, name, lv, tag, b };
		}
		Object[] parts;
		boolean built = false;

		@Override
		protected void layout(){
			super.layout();
			if (parts == null || built) return;
			built = true;
			bg.x = x; bg.y = y; bg.size( width, height );
			CharSprite s = (CharSprite) parts[0];
			s.x = x + 2 + (22 - s.width * s.scale.x) / 2f;
			s.y = y + height - 3 - s.height * s.scale.y;
			PixelScene.align( s );
			RenderedTextBlock name = (RenderedTextBlock) parts[1], lv = (RenderedTextBlock) parts[2], tag = (RenderedTextBlock) parts[3];
			TamerPartner.Bond b = (TamerPartner.Bond) parts[4];
			float tx = x + 27;
			name.setPos( tx, y + 2 );
			lv.setPos( name.right() + 3, y + 2 );
			tag.setPos( x + width - tag.width() - 2, y + 2 );
			float bw = width - 27 - 3;
			float hr = m.HT <= 0 ? 0 : m.HP / (float) m.HT;
			bar( this, tx, y + 11, bw, 3, hr, hpColor( hr ), 0x3A1010 );
			float er = b == null || b.level >= TamerPartner.MAX_LEVEL ? 1f : b.exp / (float) TamerPartner.expToLevel( b.level );
			bar( this, tx, y + 15, bw, 2, er, 0x60B8FF, 0x101A30 );
			//기술 아이콘 (작게)
			if (b != null){
				float ix = tx;
				ArrayList<TamerPartner.Skill> all = new ArrayList<>();
				all.addAll( b.stars() );
				all.addAll( b.skills );
				for (TamerPartner.Skill k : all){
					Image i = skillIcon( k, false );
					i.x = ix; i.y = y + 18;
					add( i );
					ix += 9;
				}
			}
		}

		@Override
		protected void onClick(){
			hide();
			GameScene.show( new WndPartner( cap, m ) );
		}
	}

	// ───────────────────────── 동료 창 ─────────────────────────

	//소환사의 창은 남빛·은 테두리 (테이머와 구분)
	public static com.watabou.noosa.NinePatch chromeFor( TamingCapsule cap ){
		if (cap instanceof com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonVault) return com.shatteredpixel.shatteredpixeldungeon.ui.SummonPane.windowChrome();
		return com.shatteredpixel.shatteredpixeldungeon.Chrome.get( com.shatteredpixel.shatteredpixeldungeon.Chrome.Type.WINDOW );
	}

	//소환수(동료) 창
	//  위: 목록 · 설명 · 앞뒤 소환수로 넘기기
	//  머리: 그림과 상태, 이름·별·레벨·유형, 체력·경험치 막대(숫자는 막대 안)
	//  능력치 네 칸 → 기술 칸(그림 + 이름, 누르면 설명·빈 칸은 배우기) → 단추(꺼내기 · 고유기 · 승급/진화/역소환)
	//  가로 화면에서는 능력치와 기술을 나란히 놓음
	public static class WndPartner extends Window {

		private static final int CELL_H = 18, CELL_STEP = 20;

		private final TamingCapsule cap;
		private final Mob m;
		private final TamerPartner.Bond b;
		private final boolean vault, out;
		//칸 바탕 (소환사는 남빛, 테이머는 가죽빛)
		private final int cellBg, cellOff;

		public WndPartner( final TamingCapsule cap, final Mob m ){
			super( 0, 0, chromeFor( cap ) );
			this.cap = cap;
			this.m = m;
			b = m.buff( TamerPartner.Bond.class );
			vault = cap instanceof com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonVault;
			out = TamerPartner.activePartners().contains( m );
			cellBg = vault ? 0xFF2C2A50 : 0xFF3A3038;
			cellOff = vault ? 0xFF1A1834 : 0xFF261F26;

			//창 틀까지 화면 안에 들어오는 너비
			boolean land = PixelScene.landscape();
			int W = Math.min( land ? 246 : 126, (int) PixelScene.uiCamera.width - chrome.marginHor() );
			float col = land ? (W - 8) / 2f : W;

			topBar( W );
			float top = 17;
			float left = statRow( 0, head( 0, top, col ) + 3, col );
			float right = skills( land ? col + 8 : 0, land ? top : left + 5, col );
			float y = actions( Math.max( left, right ) + 5, W, land );
			resize( W, (int) Math.ceil( y ) );
		}

		private void reopen( Mob other ){
			hide();
			GameScene.show( new WndPartner( cap, other ) );
		}

		private String txt( String key, Object... args ){
			return Messages.get( WndTamer.class, key, args );
		}

		//너비에 맞는 가장 큰 글자로 (max부터 한 단계씩 줄임)
		private static RenderedTextBlock fitText( String s, float w, int max, int min ){
			for (int sz = max; sz > min; sz--){
				RenderedTextBlock t = PixelScene.renderTextBlock( s, sz );
				if (t.width() <= w) return t;
				t.destroy();
			}
			return PixelScene.renderTextBlock( s, min );
		}

		private static int fitSize( String s, float w, int max, int min ){
			for (int sz = max; sz > min; sz--) if (textWidth( s, sz ) <= w) return sz;
			return min;
		}

		private static float textWidth( String s, int size ){
			RenderedTextBlock t = PixelScene.renderTextBlock( s, size );
			float w = t.width();
			t.destroy();
			return w;
		}

		private void block( float x, float y, float w, float h, int argb ){
			ColorBlock c = new ColorBlock( w, h, argb );
			c.x = x; c.y = y;
			add( c );
		}

		private void center( RenderedTextBlock t, float x, float y, float w, float h ){
			t.setPos( x + (w - t.width()) / 2f, y + (h - t.height()) / 2f );
			PixelScene.align( t );
			add( t );
		}

		// ── 맨 위 줄
		private void topBar( int W ){
			RedButton list = new RedButton( txt( "to_list" ), 7 ){
				@Override
				protected void onClick(){
					hide();
					GameScene.show( WndTamer.open( cap ) );
				}
			};
			list.setRect( 0, 0, Math.max( 28, list.reqWidth() + 6 ), 14 );
			add( list );
			IconButton info = new IconButton( Icons.get( Icons.INFO ) ){
				@Override
				protected void onClick(){
					showInfo();
				}
			};
			info.setRect( list.right() + 2, 0, 16, 14 );
			add( info );

			//앞뒤 소환수로 바로 넘기기 (목록과 같은 차례)
			ArrayList<Mob> shown = vault ? WndSummonBook.order( cap ) : cap.partners();
			final ArrayList<Mob> all = shown.contains( m ) ? shown : cap.partners();   //목록의 별 거르개에 걸러진 소환수면 모두를 넘김
			final int at = all.indexOf( m );
			if (all.size() < 2 || at < 0) return;
			IconButton next = new IconButton( Icons.RIGHTARROW.get() ){
				@Override
				protected void onClick(){
					reopen( all.get( (at + 1) % all.size() ) );
				}
			};
			next.setRect( W - 18, 0, 18, 14 );
			add( next );
			RenderedTextBlock n = PixelScene.renderTextBlock( (at + 1) + "/" + all.size(), 6 );
			float nw = Math.max( 18, n.width() + 2 );
			center( n, W - 18 - nw, 0, nw, 14 );
			IconButton prev = new IconButton( Icons.LEFTARROW.get() ){
				@Override
				protected void onClick(){
					reopen( all.get( (at + all.size() - 1) % all.size() ) );
				}
			};
			prev.setRect( W - 36 - nw, 0, 18, 14 );
			add( prev );
		}

		//유형과 레벨당 성장, 종 설명
		private void showInfo(){
			TamerPartner.Kind k = TamerPartner.kindOf( m );
			String t = "_" + txt( "kind_" + k.name().toLowerCase( java.util.Locale.ENGLISH ) ) + "_\n" + txt( "growth_" + k.name().toLowerCase( java.util.Locale.ENGLISH ) ) + "\n\n" + m.description();
			GameScene.show( new WndTitledMessage( portrait( m, 24 ), Messages.titleCase( m.name() ), t ) );
		}

		// ── 머리
		private float head( float x, float y, float w ){
			final int BOX = 40, STRIP = 10;
			boolean ready = out || cap.canSummon( m );
			block( x, y, BOX, BOX + 6, vault ? 0xFF0A0818 : 0xFF1A1418 );
			CharSprite s = portrait( m, 32 );
			s.x = x + (BOX - s.width * s.scale.x) / 2f;
			s.y = y + BOX + 6 - STRIP - 1 - s.height * s.scale.y;
			PixelScene.align( s );
			add( s );
			//그림 아래: 지금 어디 있는지
			block( x, y + BOX + 6 - STRIP, BOX, STRIP, out ? 0xFF2A6A38 : ready ? cellBg : 0xFF7A3E1E );
			center( fitText( out ? txt( "out" ) : ready ? txt( vault ? "vault_in" : "in" ) : txt( "resting" ), BOX - 2, 6, 5 ),
					x, y + BOX + 6 - STRIP, BOX, STRIP );

			float tx = x + BOX + 4, tw = w - BOX - 4;
			RenderedTextBlock name = fitText( Messages.titleCase( m.name() ), tw, 9, 6 );
			name.maxWidth( (int) tw );
			name.hardlight( b != null && !b.stars().isEmpty() ? 0xFFD84A : TITLE_COLOR );
			name.setPos( tx, y + Math.max( 0, (11 - name.height()) / 2f ) );
			PixelScene.align( name );
			add( name );
			float ly = Math.max( y + 12, name.bottom() + 1 );
			RenderedTextBlock lv = PixelScene.renderTextBlock( (b != null && b.stars > 0 ? txt( "stars", b.stars ) + "  " : "") + txt( "lv", b == null ? 1 : b.level ), 6 );
			lv.hardlight( b != null && b.stars > 0 ? WndSummonBook.STAR_COL[Math.min( 5, b.stars )] & 0xFFFFFF : 0x9FE0FF );
			lv.setPos( tx, ly );
			PixelScene.align( lv );
			add( lv );
			TamerPartner.Kind k = TamerPartner.kindOf( m );
			RenderedTextBlock kt = PixelScene.renderTextBlock( txt( "kind_" + k.name().toLowerCase( java.util.Locale.ENGLISH ) ), 6 );
			kt.hardlight( kindColor( k ) );
			kt.setPos( tx + tw - kt.width(), ly );
			PixelScene.align( kt );
			add( kt );

			//막대 둘 (숫자는 막대 안에)
			float by = y + BOX + 6 - 22;
			float hr = m.HT <= 0 ? 0 : m.HP / (float) m.HT;
			gauge( tx, by, tw, hr, hr > 0.5f ? 0x3E9A34 : hr > 0.25f ? 0xB08020 : 0xB83428, 0x3A1010, txt( "hp", m.HP, m.HT ) );
			boolean max = b == null || b.level >= TamerPartner.MAX_LEVEL;
			boolean capped = !max && b.level >= TamerPartner.levelCap();
			gauge( tx, by + 12, tw, max ? 1f : b.exp / (float) TamerPartner.expToLevel( b.level ), 0x3C78C0, 0x101A30,
					max ? txt( "exp_max" ) : txt( "exp", b.exp, TamerPartner.expToLevel( b.level ) ) + (capped ? " " + txt( "capped" ) : "") );
			return y + BOX + 6;
		}

		private void gauge( float x, float y, float w, float ratio, int fg, int bg, String s ){
			bar( this, x, y, w, 10, ratio, fg, bg );
			center( fitText( s, w - 2, 6, 5 ), x, y, w, 10 );
		}

		// ── 능력치 네 칸 (공격력·방어는 두 숫자라 넓게)
		private float statRow( float x, float y, float w ){
			int[] n = statNums( m );
			if (n == null) return y;
			String[] name = { "stat_atk", "stat_def", "stat_acc", "stat_eva" };
			String[] val = { n[0] + "-" + n[1], "0-" + n[4], Integer.toString( n[2] ), Integer.toString( n[3] ) };
			float unit = (w - 3) / 10f;
			float[] bw = { unit * 3, unit * 3, unit * 2, unit * 2 };
			for (int i = 0; i < 4; i++){
				block( x, y, bw[i], 19, cellOff );
				RenderedTextBlock t = fitText( txt( name[i] ), bw[i] - 2, 6, 5 );
				t.hardlight( 0xA8A8C0 );
				center( t, x, y + 1, bw[i], 8 );
				RenderedTextBlock v = fitText( val[i], bw[i] - 2, 7, 5 );
				v.hardlight( 0xFFF08A );
				center( v, x, y + 9, bw[i], 9 );
				x += bw[i] + 1;
			}
			return y + 19;
		}

		// ── 기술 칸
		private float skills( float x, float y, float w ){
			int slots = b == null ? 1 : TamerPartner.skillSlots( b.level );
			int known = b == null ? 0 : b.skills.size();
			RenderedTextBlock head = PixelScene.renderTextBlock( txt( "skills_count", known, slots ), 7 );
			head.hardlight( TITLE_COLOR );
			head.setPos( x, y + (14 - head.height()) / 2f );
			PixelScene.align( head );
			add( head );
			boolean can = com.shatteredpixel.shatteredpixeldungeon.ui.SummonPane.canLearn( m );
			RedButton teach = new RedButton( txt( "teach_points", b == null ? 0 : b.tp ), 7 ){
				@Override
				protected void onClick(){
					openTeach();
				}
			};
			if (can) teach.textColor( 0x80FF80 );
			float tw = Math.min( w - head.width() - 4, teach.reqWidth() + 8 );
			teach.setRect( x + w - tw, y, tw, 14 );
			add( teach );
			y += 16;

			ArrayList<Cell> cells = new ArrayList<>();
			if (b != null){
				for (TamerPartner.Skill k : b.stars()) cells.add( new Cell( k ) );
				for (TamerPartner.Skill k : b.skills) cells.add( new Cell( k ) );
			}
			//빈 칸 (누르면 배우기), 그다음에 열릴 칸 하나
			for (int i = known; i < slots; i++) cells.add( new Cell( true, txt( "slot_open" ) ) );
			if (slots < 5) cells.add( new Cell( false, txt( "slot_lock", slots <= 2 ? 8 : slots == 3 ? 15 : 22 ) ) );
			//석상이 들고 있던 장비 (누르면 보너스와 마법부여 설명)
			if (b != null && b.gearWeapon() != null) cells.add( new Cell( b.gearWeapon(), gearText( true ) ) );
			if (b != null && b.gearArmor() != null) cells.add( new Cell( b.gearArmor(), gearText( false ) ) );

			float cw = (w - 2) / 2f;
			for (int i = 0; i < cells.size(); i++){
				Cell c = cells.get( i );
				c.setRect( x + (i % 2) * (cw + 2), y + (i / 2) * CELL_STEP, cw, CELL_H );
				add( c );
			}
			return y + (cells.size() + 1) / 2 * CELL_STEP - (CELL_STEP - CELL_H);
		}

		private void openTeach(){
			hide();
			if (TamerPartner.bond( m ) != null) GameScene.show( new WndTeach( cap, m ) );
		}

		private String gearText( boolean weapon ){
			String t = weapon ? txt( "gear_weapon", b.gearDmgPct(), b.gearAcc() ) : txt( "gear_armor", b.gearDR(), b.gearEva() );
			String e = "";
			if (weapon && b.gearWeapon().enchantment != null) e = txt( "gear_ench", Messages.titleCase( b.gearWeapon().enchantment.name() ), b.gearWeapon().enchantment.desc() );
			if (!weapon && b.gearArmor().glyph != null) e = txt( "gear_glyph", Messages.titleCase( b.gearArmor().glyph.name() ), b.gearArmor().glyph.desc() );
			if (!e.isEmpty()) t += "\n\n" + e + "\n\n" + txt( "gear_proc", Math.round( TamerPartner.gearProcBonus( m ) * 100 ) );
			return t;
		}

		//칸 하나: 그림 + 이름. 기술·빈 칸·잠긴 칸·장비가 같은 모양
		private class Cell extends Button {
			private final ColorBlock bg, edge;
			private final Image icon;
			private final RenderedTextBlock label;
			private com.watabou.noosa.BitmapText cd;
			private final TamerPartner.Skill skill;
			private final com.shatteredpixel.shatteredpixeldungeon.items.Item gear;
			private final String gearDesc;
			private final boolean open;

			Cell( TamerPartner.Skill k ){
				this( k, null, null, false, k.title(), cellBg, k.exclusive ? 0xFFFFD84A : k.unique ? 0xFFD890E8 : 0xFF9AA8D8 );
			}
			Cell( boolean open, String s ){
				this( null, null, null, open, s, cellOff, open ? 0xFF4E9A5A : 0 );
			}
			Cell( com.shatteredpixel.shatteredpixeldungeon.items.Item gear, String desc ){
				this( null, gear, desc, false, Messages.titleCase( gear.title() ), cellBg, 0xFFC0A060 );
			}

			private Cell( TamerPartner.Skill skill, com.shatteredpixel.shatteredpixeldungeon.items.Item gear, String gearDesc, boolean open, String s, int back, int line ){
				super();
				this.skill = skill; this.gear = gear; this.gearDesc = gearDesc; this.open = open;
				add( bg = new ColorBlock( 1, 1, back ) );
				edge = line == 0 ? null : new ColorBlock( 1, 1, line );
				if (edge != null) add( edge );
				icon = skill != null ? skillIcon( skill, true ) : gear != null ? new ItemSprite( gear ) : null;
				if (icon != null) add( icon );
				//칸보다 긴 낱말이 있으면 한 단계 작게
				int size = 6;
				if (icon != null) for (String word : s.split( " " )) size = Math.min( size, fitSize( word, 36, 6, 5 ) );
				label = PixelScene.renderTextBlock( s, size );
				label.hardlight( open ? 0x80FF80 : icon == null ? 0x7A7A90 : 0xFFFFFF );
				add( label );
				int left = skill == null ? 0 : b.cooldown( skill );
				if (left > 0){
					icon.alpha( 0.35f );
					cd = new com.watabou.noosa.BitmapText( Integer.toString( left ), PixelScene.pixelFont );
					cd.measure();
					add( cd );
				}
			}

			@Override
			protected void layout(){
				super.layout();
				if (label == null) return;
				bg.x = x; bg.y = y; bg.size( width, height );
				if (edge != null){ edge.x = x; edge.y = y; edge.size( 1, height ); }
				if (icon == null){
					label.setPos( x + (width - label.width()) / 2f, y + (height - label.height()) / 2f );
					PixelScene.align( label );
					return;
				}
				icon.x = x + 2 + (16 - icon.width()) / 2f;
				icon.y = y + (height - icon.height()) / 2f;
				PixelScene.align( icon );
				if (cd != null){
					cd.x = x + 2 + (16 - cd.width()) / 2f;
					cd.y = y + (height - cd.baseLine()) / 2f;
					PixelScene.align( cd );
				}
				label.maxWidth( (int) (width - 20) );
				label.setPos( x + 19, y + (height - label.height()) / 2f );
				PixelScene.align( label );
			}

			@Override
			protected void onPointerDown(){
				if (skill != null || gear != null || open) bg.brightness( 1.5f );
			}
			@Override
			protected void onPointerUp(){
				bg.resetColor();
			}
			@Override
			protected void onClick(){
				if (skill != null) showSkill( skill, b, m );
				else if (gear != null) GameScene.show( new WndTitledMessage( new ItemSprite( gear ), Messages.titleCase( gear.title() ), gearDesc ) );
				else if (open) openTeach();
			}
		}

		// ── 단추
		private float actions( float y, float W, boolean land ){
			//꺼내기·들여보내기 (5성 전설은 옆에 전용 창 단추)
			float aw = land ? (W - 8) / 2f : W;
			final boolean legend = com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.LegendVoice.isLegend( m );
			float bw = legend ? (aw - 2) * 0.62f : aw;
			boolean ready = out || cap.canSummon( m );
			String label = out ? txt( vault ? "vault_recall" : "recall" ) : ready ? txt( "summon" ) : txt( "rest_until", cap.restPercent() );
			RedButton b1 = new RedButton( label, fitSize( label, bw - 6, 9, 6 ) ){
				@Override
				protected void onClick(){
					hide();
					if (out) cap.recall( m ); else cap.summon( m );
				}
			};
			b1.enable( ready );
			b1.setRect( 0, y, bw, 20 );
			add( b1 );
			if (legend){
				String st = Messages.get( com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.LegendVoice.class, "story" );
				RedButton story = new RedButton( st, fitSize( st, aw - bw - 8, 9, 6 ) ){
					@Override
					protected void onClick(){
						GameScene.show( new WndLegend( m ) );
					}
				};
				story.textColor( 0xFFD84A );
				story.setRect( bw + 2, y, aw - bw - 2, 20 );
				add( story );
			}
			//고유기: 나와 있을 때 영웅이 직접 씀 (영웅 1턴)
			if (b != null){
				float ax = land ? aw + 8 : 0;
				float ay = land ? y : y + 22;
				active( ax, ay, aw );
				y = ay + 20;
			} else y += 20;
			y = grow( y + 3, W );
			return y;
		}

		private void active( float x, float y, float w ){
			final TamerPartner.Active act = TamerPartner.activeOf( m );
			final boolean ready = out && b.activeReady() && Dungeon.hero.ready;
			String wait = b.activeCd > 0 ? " " + txt( "active_cd", b.activeCd ) : "";
			String label = txt( "active", act.title() ) + wait;
			if (textWidth( label, 6 ) > w - 26) label = act.title() + wait;   //길면 앞의 '고유기:'를 뺌 (영어)
			RedButton ab = new RedButton( label, fitSize( label, w - 26, 9, 6 ) ){
				@Override
				protected void onClick(){
					hide();
					if (b.useActive( m )){
						Dungeon.hero.sprite.zap( m.pos );
						Dungeon.hero.spendAndNext( 1f );
					} else {
						GLog.w( Messages.get( WndTamer.class, "active_fail", act.title() ) );
					}
				}
			};
			ab.enable( ready );
			if (ready) ab.textColor( act.color );
			ab.setRect( x, y, w - 20, 20 );
			add( ab );
			IconButton info = new IconButton( Icons.get( Icons.INFO ) ){
				@Override
				protected void onClick(){
					GameScene.show( new WndTitledMessage( portrait( m, 24 ), act.title(),
							act.desc() + (out ? "" : "\n\n" + txt( "active_out" )) ) );
				}
			};
			info.setRect( x + w - 18, y, 18, 20 );
			add( info );
		}

		// ── 키우기 줄: 승급 · 진화 · 역소환 (쓸 수 있는 것만 같은 너비로), 테이머는 진화 · 놓아주기
		private float grow( float y, float W ){
			ArrayList<RedButton> row = new ArrayList<>();
			ArrayList<Float> share = new ArrayList<>();
			final int stars = b == null ? 0 : b.stars;
			if (com.shatteredpixel.shatteredpixeldungeon.items.summoner.Summoning.canAscend( m )){
				RedButton asc = new RedButton( txt( "ascend_to", stars + 1 ), 7 ){
					@Override
					protected void onClick(){
						ascendMenu( cap, m, WndPartner.this );
					}
				};
				//재료가 모였으면 금빛
				int have = com.shatteredpixel.shatteredpixeldungeon.items.summoner.Summoning.materials( cap, m ).size()
						+ com.shatteredpixel.shatteredpixeldungeon.items.summoner.TimeCrystal.count( Dungeon.hero, stars );
				boolean enough = have >= com.shatteredpixel.shatteredpixeldungeon.items.summoner.Summoning.copiesNeeded( stars ) - 1;
				asc.textColor( enough ? 0xFFE070 : 0xB0A890 );
				row.add( asc ); share.add( 1f );
			}
			if (!com.shatteredpixel.shatteredpixeldungeon.items.summoner.Summoning.evolutions( m, stars ).isEmpty()){
				RedButton evo = new RedButton( txt( "sm_evolve" ), 7 ){
					@Override
					protected void onClick(){
						evolveMenu( cap, m, WndPartner.this );
					}
				};
				evo.textColor( 0x90F0C0 );
				row.add( evo ); share.add( 1f );
			}
			if (com.shatteredpixel.shatteredpixeldungeon.items.summoner.Summoning.canUnsummon( m )){
				RedButton un = new RedButton( txt( "unsummon_yes" ), 7 ){
					@Override
					protected void onClick(){
						unsummonOne( cap, m, WndPartner.this );
					}
				};
				un.textColor( 0xA0C8FF );
				row.add( un ); share.add( 1f );
			}
			//테이머: 정해진 레벨에 닿으면 진화 (갈래가 둘이면 창에서 고름. 레벨이 모자라도 어떤 모습이 되는지는 볼 수 있음)
			final ArrayList<TamerPartner.Evolution> evs = TamerPartner.evolutionsOf( m );
			if (!evs.isEmpty()){
				boolean ready = false;
				int need = 99;
				for (TamerPartner.Evolution e : evs){
					ready |= TamerPartner.canEvolve( m, e );
					need = Math.min( need, e.level );
				}
				String toName = Messages.get( evs.get( 0 ).to, "name" );
				String label = evs.size() > 1 ? (ready ? txt( "evolve_pick" ) : txt( "evolve_pick_lv", need ))
						: ready ? txt( "evolve", toName ) : txt( "evolve_lv", toName, need );
				RedButton evo = new RedButton( label, fitSize( label, W * 0.68f - 8, 7, 5 ) ){
					@Override
					protected void onClick(){
						evolveMenu( cap, m, evs, WndPartner.this );
					}
				};
				evo.textColor( ready ? 0xFFE070 : 0xA09888 );
				row.add( evo ); share.add( 2.2f );
			}
			//놓아주기는 칸 수가 정해진 테이머의 캡슐에만 (소환서는 담는 수 제한이 없고 역소환이 있음)
			if (!vault){
				RedButton free = new RedButton( txt( "release" ), 7 ){
					@Override
					protected void onClick(){
						GameScene.show( new WndOptions( Messages.titleCase( m.name() ),
								Messages.get( WndTamer.class, "release_confirm", m.name() ),
								Messages.get( WndTamer.class, "release_yes" ), Messages.get( WndTamer.class, "release_no" ) ){
							@Override
							protected void onSelect( int i ){
								if (i == 0){
									WndPartner.this.hide();
									cap.release( m );
								}
							}
						} );
					}
				};
				free.textColor( 0xB0B0B0 );
				row.add( free ); share.add( 1f );
			}
			if (row.isEmpty()) return y - 3;
			float sum = 0;
			for (float f : share) sum += f;
			float unit = (W - 2 * (row.size() - 1)) / sum, x = 0;
			//놓아주기만 남으면 크게 두지 않고 오른쪽 끝에 작게
			if (!vault && row.size() == 1){ unit = Math.min( W, 44 ); x = W - unit; }
			for (int i = 0; i < row.size(); i++){
				float bw = unit * share.get( i );
				row.get( i ).setRect( x, y, bw, 17 );
				add( row.get( i ) );
				x += bw + 2;
			}
			return y + 17;
		}
	}

	// ───────────────────────── 소환사: 승급 ─────────────────────────

	static void ascendMenu( final TamingCapsule cap, final Mob m, final Window from ){
		final TamerPartner.Bond b = m.buff( TamerPartner.Bond.class );
		if (b == null) return;
		final int st = b.stars;
		final int need = com.shatteredpixel.shatteredpixeldungeon.items.summoner.Summoning.copiesNeeded( st ) - 1;
		final ArrayList<Mob> cands = com.shatteredpixel.shatteredpixeldungeon.items.summoner.Summoning.materials( cap, m );
		final int crystals = com.shatteredpixel.shatteredpixeldungeon.items.summoner.TimeCrystal.count( com.shatteredpixel.shatteredpixeldungeon.Dungeon.hero, st );
		String body = Messages.get( WndTamer.class, "ascend_desc", m.name(), st, st + 1, need + 1, cands.size() );
		body += "\n" + Messages.get( WndTamer.class, "ascend_crystal_desc", st, crystals );
		//이번 승급으로 새로 열리는 진화
		StringBuilder evo = new StringBuilder();
		for (Class<? extends com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonMob> n : com.shatteredpixel.shatteredpixeldungeon.items.summoner.Summoning.evolutions( m, st + 1 )){
			if (evo.length() > 0) evo.append( ", " );
			evo.append( Messages.get( n, "name" ) );
		}
		if (evo.length() > 0) body += "\n" + Messages.get( WndTamer.class, "ascend_evo_desc", evo.toString() );
		ArrayList<String> opts = new ArrayList<>();
		opts.add( Messages.get( WndTamer.class, "ascend_by_merge", need ) );
		opts.add( Messages.get( WndTamer.class, "release_no" ) );
		GameScene.show( new WndOptions( Messages.titleCase( m.name() ), body, opts.toArray( new String[0] ) ){
			@Override
			protected boolean enabled( int i ){
				if (i == 0) return cands.size() + crystals >= need;
				return true;
			}
			@Override
			protected void onSelect( int i ){
				if (i == 0){
					pickMaterial( cap, m, from, need, new ArrayList<Mob>(), 0, 0 );
				}
			}
		} );
	}

	//재료를 하나씩 고름 (같은 별 소환수 또는 시공의 결정) → 다 고르면 확인
	static void pickMaterial( final TamingCapsule cap, final Mob m, final Window from, final int need, final ArrayList<Mob> chosen, final int crys, final int page ){
		final ArrayList<Mob> left = com.shatteredpixel.shatteredpixeldungeon.items.summoner.Summoning.materials( cap, m );
		left.removeAll( chosen );
		final int st = com.shatteredpixel.shatteredpixeldungeon.items.summoner.Summoning.stars( m );
		final int crysLeft = com.shatteredpixel.shatteredpixeldungeon.items.summoner.TimeCrystal.count( com.shatteredpixel.shatteredpixeldungeon.Dungeon.hero, st ) - crys;
		if (chosen.size() + crys >= need){
			StringBuilder names = new StringBuilder();
			for (Mob o : chosen){
				if (names.length() > 0) names.append( ", " );
				TamerPartner.Bond ob = o.buff( TamerPartner.Bond.class );
				names.append( Messages.get( WndTamer.class, "ascend_item", Messages.titleCase( o.name() ), ob == null ? 1 : ob.level ) );
			}
			if (crys > 0){
				if (names.length() > 0) names.append( ", " );
				names.append( Messages.get( WndTamer.class, "ascend_crystal_item", st, crys ) );
			}
			GameScene.show( new WndOptions( Messages.titleCase( m.name() ),
					Messages.get( WndTamer.class, "ascend_confirm", names.toString(), m.name(), st + 1 ),
					Messages.get( WndTamer.class, "ascend_yes" ), Messages.get( WndTamer.class, "release_no" ) ){
				@Override
				protected void onSelect( int i ){
					if (i == 0){
						from.hide();
						com.shatteredpixel.shatteredpixeldungeon.items.summoner.Summoning.ascend( cap, m, chosen, crys );
						afterAscend( cap, m );
					}
				}
			} );
			return;
		}
		if (left.isEmpty() && crysLeft <= 0) return;
		//같은 종·같은 레벨은 한 줄로 묶음 (책 속에 있는 것부터 씀). 재료가 많아도 화면을 넘지 않게 여섯 줄씩
		final ArrayList<ArrayList<Mob>> groups = new ArrayList<>();
		for (int pass = 0; pass < 2; pass++){
			for (Mob o : left){
				boolean out = TamerPartner.activePartners().contains( o );
				if (out != (pass == 1)) continue;
				ArrayList<Mob> into = null;
				if (!out) for (ArrayList<Mob> g : groups){
					Mob h = g.get( 0 );
					if (h.getClass() == o.getClass() && h.name().equals( o.name() ) && bondLevel( h ) == bondLevel( o )){ into = g; break; }
				}
				if (into == null){
					into = new ArrayList<>();
					//낮은 레벨이 위로 오게 끼워 넣음 (나와 있는 소환수는 맨 뒤)
					int at = groups.size();
					if (!out) for (int i = 0; i < groups.size(); i++) if (bondLevel( groups.get( i ).get( 0 ) ) > bondLevel( o )){ at = i; break; }
					groups.add( at, into );
				}
				into.add( o );
			}
		}
		final int perPage = 6;
		final int pages = Math.max( 1, (groups.size() + perPage - 1) / perPage );
		final int pg = Math.min( page, pages - 1 );
		final int first = pg * perPage, shown = Math.min( perPage, groups.size() - first );
		final boolean withCrystal = crysLeft > 0;
		final boolean more = pages > 1;
		String[] opts = new String[shown + (withCrystal ? 1 : 0) + (more ? 1 : 0) + 1];
		int k = 0;
		if (withCrystal) opts[k++] = Messages.get( WndTamer.class, "ascend_use_crystal", st, crysLeft );
		for (int i = 0; i < shown; i++){
			ArrayList<Mob> g = groups.get( first + i );
			Mob o = g.get( 0 );
			opts[k++] = Messages.get( WndTamer.class, "ascend_item", Messages.titleCase( o.name() ), bondLevel( o ) )
					+ (g.size() > 1 ? " x" + g.size() : "")
					+ (TamerPartner.activePartners().contains( o ) ? " " + Messages.get( WndTamer.class, "out" ) : "");
		}
		if (more) opts[k++] = Messages.get( WndTamer.class, "ascend_more", pg + 1, pages );
		opts[k] = Messages.get( WndTamer.class, "release_no" );
		GameScene.show( new WndOptions( Messages.titleCase( m.name() ),
				Messages.get( WndTamer.class, "ascend_pick", chosen.size() + crys + 1, need ), opts ){
			@Override
			protected void onSelect( int i ){
				if (withCrystal && i == 0){
					pickMaterial( cap, m, from, need, chosen, crys + 1, pg );
					return;
				}
				int j = i - (withCrystal ? 1 : 0);
				if (j >= 0 && j < shown){
					chosen.add( groups.get( first + j ).get( 0 ) );
					pickMaterial( cap, m, from, need, chosen, crys, pg );
				} else if (more && j == shown){
					pickMaterial( cap, m, from, need, chosen, crys, (pg + 1) % pages );
				}
			}
		} );
	}

	private static int bondLevel( Mob o ){
		TamerPartner.Bond b = o.buff( TamerPartner.Bond.class );
		return b == null ? 1 : b.level;
	}

	//승급한 뒤: 소환수 창을 다시 열고, 진화할 수 있으면 이어서 물어봄
	static void afterAscend( TamingCapsule cap, Mob m ){
		WndPartner w = new WndPartner( cap, m );
		GameScene.show( w );
		if (!com.shatteredpixel.shatteredpixeldungeon.items.summoner.Summoning.evolutions( m, com.shatteredpixel.shatteredpixeldungeon.items.summoner.Summoning.stars( m ) ).isEmpty()) evolveMenu( cap, m, w );
	}

	//진화할 모습을 고름. 오른쪽 i 단추로 그 모습의 설명을 볼 수 있고, 나중에 해도 됨
	static void evolveMenu( final TamingCapsule cap, final Mob m, final Window from ){
		final ArrayList<Class<? extends com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonMob>> to =
				com.shatteredpixel.shatteredpixeldungeon.items.summoner.Summoning.evolutions( m, com.shatteredpixel.shatteredpixeldungeon.items.summoner.Summoning.stars( m ) );
		if (to.isEmpty()) return;
		String[] opts = new String[to.size() + 1];
		for (int i = 0; i < to.size(); i++) opts[i] = Messages.get( WndTamer.class, "evolve", Messages.get( to.get( i ), "name" ) );
		opts[to.size()] = Messages.get( WndTamer.class, "sm_evolve_later" );
		GameScene.show( new WndOptions( portrait( m, 16 ), Messages.titleCase( m.name() ),
				Messages.get( WndTamer.class, "sm_evolve_desc", m.name() ), opts ){
			@Override
			protected boolean hasInfo( int i ){ return i < to.size(); }
			@Override
			protected void onInfo( int i ){
				Mob n = com.watabou.utils.Reflection.newInstance( to.get( i ) );
				if (n != null) GameScene.show( new WndTitledMessage( portrait( n, 32 ), Messages.titleCase( n.name() ), n.description() ) );
			}
			@Override
			protected void onSelect( int i ){
				if (i < 0 || i >= to.size()) return;
				from.hide();
				Mob n = com.shatteredpixel.shatteredpixeldungeon.items.summoner.Summoning.evolve( cap, m, to.get( i ) );
				GameScene.show( new WndPartner( cap, n == null ? m : n ) );
			}
		} );
	}

	//테이머 동료의 진화: 모습마다 단추 하나, 오른쪽 i 단추로 그 모습의 설명·유형·전용 능력을 봄
	static void evolveMenu( final TamingCapsule cap, final Mob m, final ArrayList<TamerPartner.Evolution> to, final Window from ){
		boolean ready = false;
		int need = 99;
		for (TamerPartner.Evolution e : to){
			ready |= TamerPartner.canEvolve( m, e );
			need = Math.min( need, e.level );
		}
		String[] opts = new String[to.size() + 1];
		for (int i = 0; i < to.size(); i++) opts[i] = Messages.titleCase( Messages.get( to.get( i ).to, "name" ) );
		opts[to.size()] = Messages.get( WndTamer.class, "sm_evolve_later" );
		String txt = Messages.get( WndTamer.class, to.size() > 1 ? "evolve_desc_two" : "evolve_desc_one", m.name() );
		if (!ready) txt += "\n\n" + Messages.get( WndTamer.class, "evolve_need", need );
		GameScene.show( new WndOptions( portrait( m, 16 ), Messages.titleCase( m.name() ), txt, opts ){
			@Override
			protected boolean enabled( int i ){ return i >= to.size() || TamerPartner.canEvolve( m, to.get( i ) ); }
			@Override
			protected boolean hasInfo( int i ){ return i < to.size(); }
			@Override
			protected void onInfo( int i ){
				Mob n = com.watabou.utils.Reflection.newInstance( to.get( i ).to );
				if (n == null) return;
				String d = n.description() + "\n\n" + Messages.get( WndTamer.class, "evolve_kind",
						Messages.get( WndTamer.class, "kind_" + TamerPartner.kindOf( n ).name().toLowerCase( java.util.Locale.ENGLISH ) ) );
				TamerPartner.Skill s = TamerPartner.traitOf( to.get( i ).to );
				if (s != null) d += "\n\n_" + s.title() + "_: " + s.desc();
				GameScene.show( new WndTitledMessage( portrait( n, 32 ), Messages.titleCase( n.name() ), d ) );
			}
			@Override
			protected void onSelect( int i ){
				if (i < 0 || i >= to.size()) return;
				from.hide();
				cap.evolve( m, to.get( i ) );
			}
		} );
	}

	//소환수 하나 역소환 (확인 창)
	static void unsummonOne( final TamingCapsule cap, final Mob m, final Window from ){
		final int st = com.shatteredpixel.shatteredpixeldungeon.items.summoner.Summoning.stars( m );
		GameScene.show( new WndOptions( Messages.titleCase( m.name() ),
				Messages.get( WndTamer.class, "unsummon_confirm", m.name(), st ),
				Messages.get( WndTamer.class, "unsummon_yes" ), Messages.get( WndTamer.class, "release_no" ) ){
			@Override
			protected void onSelect( int i ){
				if (i == 0){
					from.hide();
					ArrayList<Mob> one = new ArrayList<>(); one.add( m );
					com.shatteredpixel.shatteredpixeldungeon.items.summoner.Summoning.unsummon( cap, com.shatteredpixel.shatteredpixeldungeon.Dungeon.hero, one );
					GameScene.show( WndTamer.open( cap ) );
				}
			}
		} );
	}

	//{ 공격력 최소, 최대, 명중, 회피, 방어 최대 }
	static int[] statNums( Mob m ){
		TamerPartner.Bond b = m.buff( TamerPartner.Bond.class );
		if (b == null) return null;
		//피해·방어 범위는 굴려 보아 어림 (게임의 난수에 영향을 주지 않게 따로 굴림)
		int dmin = Integer.MAX_VALUE, dmax = 0, drmax = 0, acc;
		Random.pushGenerator( 12345 );
		try {
			for (int i = 0; i < 40; i++){
				int d = m.damageRoll();
				dmin = Math.min( dmin, d ); dmax = Math.max( dmax, d );
				drmax = Math.max( drmax, m.drRoll() );
			}
		} catch (Exception e){
			dmin = 0;
		} finally {
			Random.popGenerator();
		}
		try { acc = m.attackSkill( null ); } catch (Exception e){ acc = 10; }
		//회피: 갑옷의 회피 배율·동료 보정까지 넣은 값
		int eva;
		try { eva = Math.round( TamerPartner.evasion( m, m.defenseSkill( null ) ) ); } catch (Exception e){ eva = Math.max( 0, m.defenseSkill + b.evaBonus() ); }
		float mul = b.dmgMul();
		return new int[]{
				Math.round( Math.max( 0, dmin ) * mul ), Math.round( dmax * mul ),
				Math.max( 1, acc + b.accBonus() ),
				Math.max( 0, eva ),
				drmax + b.drBonus() };
	}

	// ───────────────────────── 기술 가르치기 ─────────────────────────

	public static class WndTeach extends Window {

		public WndTeach( final TamingCapsule cap, final Mob m ){
			this( cap, m, !canLearnIn( m, false ) && canLearnIn( m, true ), new java.util.LinkedHashSet<TamerPartner.Skill>() );
		}

		public WndTeach( final TamingCapsule cap, final Mob m, final boolean general ){
			this( cap, m, general, new java.util.LinkedHashSet<TamerPartner.Skill>() );
		}

		//소환수 표시줄의 '+' 배지에서 (배울 수 있는 기술이 있는 쪽을 먼저 보여 줌)
		public static WndTeach ready( TamingCapsule cap, Mob m ){
			return new WndTeach( cap, m );
		}

		static boolean learnableNow( Mob m, TamerPartner.Bond b, TamerPartner.Skill k ){
			return !b.skills.contains( k ) && b.level >= TamerPartner.learnLevel( m, k ) && b.tp >= TamerPartner.learnCost( m, k );
		}

		//general=false 고유 기술 쪽 / true 유형 기술 쪽에 지금 배울 수 있는 것이 있는지
		static boolean canLearnIn( Mob m, boolean general ){
			TamerPartner.Bond b = m.buff( TamerPartner.Bond.class );
			if (b == null) return false;
			for (TamerPartner.Skill k : TamerPartner.learnable( m )){
				if (k.unique == !general && learnableNow( m, b, k )) return true;
			}
			return false;
		}

		static boolean canLearnAny( Mob m ){
			return canLearnIn( m, false ) || canLearnIn( m, true );
		}

		//general=false: 이 몬스터만의 고유 기술, true: 유형(근접·원거리·특수)의 일반 기술
		//배울 수 있는 기술은 눌러서 여러 개 고른 뒤 한 번에 배움 (고른 것은 쪽을 바꿔도 남음). 길게 누르면 설명
		private WndTeach( final TamingCapsule cap, final Mob m, final boolean general, final java.util.LinkedHashSet<TamerPartner.Skill> picked ){
			super( 0, 0, chromeFor( cap ) );
			ArrayList<TamerPartner.Skill> list = new ArrayList<>();
			if (general){
				//유형(계통) 기술: 배울 수 있는 것 가운데 고유 기술이 아닌 것 (소환수는 계통 공용 기술)
				for (TamerPartner.Skill k : TamerPartner.learnable( m )) if (!k.unique) list.add( k );
			}
			else java.util.Collections.addAll( list, TamerPartner.speciesOf( m ).uniques );
			//가로 화면은 높이가 낮아서 기술을 두세 줄로 나란히 놓음
			final int cols = PixelScene.landscape() ? Math.max( 1, Math.min( 3, (list.size() + 3) / 4 ) ) : 1;
			int W = Math.min( cols > 1 ? cols * 122 + (cols - 1) * 4 : width(), (int) PixelScene.uiCamera.width - chrome.marginHor() );   //창 틀까지 화면 안에
			final int cw = (W - (cols - 1) * 4) / cols;
			final TamerPartner.Bond b = m.buff( TamerPartner.Bond.class );
			final TamerPartner.Kind kind = TamerPartner.kindOf( m );
			final int slots = TamerPartner.skillSlots( b.level );
			//고른 것 가운데 더는 못 배우는 것은 뺌
			for (TamerPartner.Skill k : new ArrayList<>( picked )) if (!learnableNow( m, b, k )) picked.remove( k );
			int pickCost = 0;
			for (TamerPartner.Skill k : picked) pickCost += TamerPartner.learnCost( m, k );
			final int tpLeft = b.tp - pickCost;
			final int slotsLeft = slots - b.skills.size() - picked.size();

			IconTitle title = new IconTitle( portrait( m, 16 ), Messages.get( WndTamer.class, "teach_title", m.name() ) );
			title.setRect( 0, 0, W, 0 );
			add( title );
			RenderedTextBlock d = PixelScene.renderTextBlock( Messages.get( WndTamer.class, "teach_desc", b.tp, b.skills.size(), slots, b.level ), 6 );
			d.maxWidth( W );
			d.setPos( 0, title.bottom() + 3 );
			add( d );
			float y = d.bottom() + 4;
			//쪽 바꾸기: 고유 기술 / 유형 기술 (배울 수 있는 것이 있으면 초록 점)
			String nameU = Messages.get( WndTamer.class, "tab_unique" ) + (canLearnIn( m, false ) ? " +" : "");
			String nameG = Messages.get( WndTamer.class, "tab_" + kind.name().toLowerCase( java.util.Locale.ENGLISH ) ) + (canLearnIn( m, true ) ? " +" : "");
			RedButton tabU = new RedButton( nameU, WndPartner.fitSize( nameU, (W - 2) / 2f - 4, 9, 6 ) ){
				@Override
				protected void onClick(){ hide(); GameScene.show( new WndTeach( cap, m, false, picked ) ); }
			};
			RedButton tabG = new RedButton( nameG, WndPartner.fitSize( nameG, (W - 2) / 2f - 4, 9, 6 ) ){
				@Override
				protected void onClick(){ hide(); GameScene.show( new WndTeach( cap, m, true, picked ) ); }
			};
			tabU.setRect( 0, y, (W - 2) / 2f, 16 );
			tabG.setRect( tabU.right() + 2, y, (W - 2) / 2f, 16 );
			tabU.enable( general ); tabG.enable( !general );
			tabU.textColor( general ? 0xFFFFFF : 0xFFB0FF );
			tabG.textColor( !general ? 0xFFFFFF : 0xFFE070 );
			add( tabU ); add( tabG );
			y = tabU.bottom() + 3;
			int at = -1;
			for (final TamerPartner.Skill s : list){
				at++;
				final float left = (at % cols) * (cw + 4);
				final int lv = TamerPartner.learnLevel( m, s ), cost = TamerPartner.learnCost( m, s );
				final boolean known = b.skills.contains( s );
				final boolean sel = picked.contains( s );
				//고를 수 있음: 지금 배울 수 있고, 고른 것들의 점수·칸을 빼고도 남을 때 (칸이 다 찼으면 바꿔 배우기)
				final boolean can = !known && b.level >= lv && b.tp >= cost;
				final boolean pickable = sel || (can && cost <= tpLeft && slotsLeft > 0);
				Button row = new Button(){
					@Override
					protected void onClick(){
						if (sel){
							picked.remove( s );
							hide(); GameScene.show( new WndTeach( cap, m, general, picked ) );
						} else if (pickable){
							picked.add( s );
							hide(); GameScene.show( new WndTeach( cap, m, general, picked ) );
						} else if (can && slots - b.skills.size() <= 0 && picked.isEmpty()){
							//칸이 다 찼으면 예전처럼 잊을 기술을 골라 바꿈
							confirm( cap, m, s, WndTeach.this );
						} else showSkill( s, b, m );
					}
					@Override
					protected boolean onLongClick(){
						showSkill( s, b, m );
						return true;
					}
				};
				int rc = known ? 0xFF1E3226 : sel ? 0xFF24406A : (pickable || can ? 0xFF2C2430 : 0xFF1A161C);
				ColorBlock rb = new ColorBlock( cw, 18, rc ); rb.x = left; rb.y = y; add( rb );
				if (sel){
					ColorBlock edge = new ColorBlock( 2, 18, 0xFF80C0FF ); edge.x = left; edge.y = y; add( edge );
				}
				row.setRect( left, y, cw, 18 );
				add( row );
				Image ic = skillIcon( s, true );
				ic.x = left + 1; ic.y = y + 1;
				if (!can && !known) ic.alpha( 0.4f );
				add( ic );
				RenderedTextBlock n = PixelScene.renderTextBlock( (sel ? "> " : "") + s.title(), 6 );
				n.hardlight( known ? 0x80FF80 : sel ? 0xA8D8FF : (can ? (s.unique ? 0xFFC8FF : 0xFFFFFF) : 0x777777) );
				n.setPos( left + 20, y + 2 );
				add( n );
				RenderedTextBlock r = PixelScene.renderTextBlock( known ? Messages.get( WndTamer.class, "known" )
						: Messages.get( WndTamer.class, "req", lv, cost ), 6 );
				r.hardlight( known ? 0x80FF80 : sel ? 0xA8D8FF : (b.level >= lv ? (pickable ? 0xFFE070 : 0xFF9060) : 0x777777) );
				r.setPos( left + cw - r.width() - 2, y + 2 );
				add( r );
				RenderedTextBlock sd = PixelScene.renderTextBlock( s.shortDesc(), 5 );
				sd.hardlight( 0xAAAAAA );
				sd.setPos( left + 20, y + 10 );
				add( sd );
				if (at % cols == cols - 1 || at == list.size() - 1) y += 20;
			}
			RenderedTextBlock hint = PixelScene.renderTextBlock( Messages.get( WndTamer.class, slots - b.skills.size() <= 0 ? "pick_full" : "pick_hint" ), 5 );
			hint.hardlight( 0x9A9AB0 );
			hint.maxWidth( W );
			hint.setPos( 0, y + 1 );
			add( hint );
			y = hint.bottom() + 3;
			final int nPick = picked.size();
			final int cost = pickCost;
			RedButton learn = new RedButton( nPick > 0 ? Messages.get( WndTamer.class, "learn_n", nPick, cost ) : Messages.get( WndTamer.class, "learn_none" ) ){
				@Override
				protected void onClick(){
					for (TamerPartner.Skill k : new ArrayList<>( picked )) cap.teach( m, k, null );
					picked.clear();
					hide();
					GameScene.show( new WndPartner( cap, m ) );
				}
			};
			learn.enable( nPick > 0 );
			if (nPick > 0) learn.textColor( 0x80FF90 );
			learn.setRect( 0, y, W, 18 );
			add( learn );
			RedButton back = new RedButton( Messages.get( WndTamer.class, "back" ) ){
				@Override
				protected void onClick(){
					hide();
					GameScene.show( new WndPartner( cap, m ) );
				}
			};
			back.setRect( 0, learn.bottom() + 2, W, 16 );
			add( back );
			resize( W, (int) back.bottom() );
		}

		private static void confirm( final TamingCapsule cap, final Mob m, final TamerPartner.Skill s, final Window teachWnd ){
			final TamerPartner.Bond b = m.buff( TamerPartner.Bond.class );
			if (b.skills.size() < TamerPartner.skillSlots( b.level )){
				GameScene.show( new WndOptions( skillIcon( s, true ), Messages.titleCase( s.title() ),
						s.desc() + "\n\n" + Messages.get( WndTamer.class, "skill_need", TamerPartner.learnLevel( m, s ), TamerPartner.learnCost( m, s ) ),
						Messages.get( WndTamer.class, "learn" ), Messages.get( WndTamer.class, "release_no" ) ){
					@Override
					protected void onSelect( int i ){
						if (i == 0){
							teachWnd.hide();
							cap.teach( m, s, null );
							GameScene.show( new WndPartner( cap, m ) );
						}
					}
				} );
				return;
			}
			//기술 칸이 차 있으면 잊을 기술을 고름
			final ArrayList<TamerPartner.Skill> cur = new ArrayList<>( b.skills );
			String[] names = new String[cur.size() + 1];
			for (int i = 0; i < cur.size(); i++) names[i] = Messages.get( WndTamer.class, "forget", cur.get( i ).title() );
			names[cur.size()] = Messages.get( WndTamer.class, "release_no" );
			GameScene.show( new WndOptions( skillIcon( s, true ), Messages.titleCase( s.title() ),
					Messages.get( WndTamer.class, "replace_desc", m.name() ), names ){
				@Override
				protected boolean hasIcon( int index ){
					return index < cur.size();
				}
				@Override
				protected Image getIcon( int index ){
					return skillIcon( cur.get( index ), true );
				}
				@Override
				protected void onSelect( int i ){
					if (i < cur.size()){
						teachWnd.hide();
						cap.teach( m, s, cur.get( i ) );
						GameScene.show( new WndPartner( cap, m ) );
					}
				}
			} );
		}
	}
}
