/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 테이머 전용 창
 *  - 캡슐 창(WndTamer): 동료마다 한 줄 — 몬스터 그림 · 이름 · 레벨 · 체력/경험치 막대 · 기술 아이콘 · 상태(동행/쉬는 중)
 *  - 동료 창(WndPartner): 큰 그림 · 체력/경험치 막대 · 능력치 · 기술 칸(아이콘, 누르면 설명) · 꺼내기/들이기 · 가르치기 · 놓아주기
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
			name.hardlight( b != null && b.exclusive != null ? 0xFFD84A : 0xFFFFFF );
			add( name );
			TamerPartner.Kind kd = TamerPartner.kindOf( m );
			RenderedTextBlock lv = PixelScene.renderTextBlock( Messages.get( WndTamer.class, "lv", b == null ? 1 : b.level )
					+ " " + Messages.get( WndTamer.class, "kshort_" + kd.name().toLowerCase() )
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
				if (b.exclusive != null) all.add( b.exclusive );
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

	public static class WndPartner extends Window {

		public WndPartner( final TamingCapsule cap, final Mob m ){
			super( 0, 0, chromeFor( cap ) );
			int W = width();
			final TamerPartner.Bond b = m.buff( TamerPartner.Bond.class );
			final boolean out = TamerPartner.activePartners().contains( m );

			//머리: 큰 그림 + 이름·레벨·상태
			ColorBlock frame = new ColorBlock( 36, 36, 0xFF1A1418 ); frame.x = 0; frame.y = 0; add( frame );
			ColorBlock edge = new ColorBlock( 36, 1, out ? 0xFF60D040 : 0xFF8A7A90 ); edge.x = 0; edge.y = 35; add( edge );
			CharSprite s = portrait( m, 32 );
			s.x = (36 - s.width * s.scale.x) / 2f; s.y = 34 - s.height * s.scale.y;
			PixelScene.align( s );
			add( s );
			RenderedTextBlock name = PixelScene.renderTextBlock( Messages.titleCase( m.name() ), 9 );
			name.hardlight( b != null && b.exclusive != null ? 0xFFD84A : TITLE_COLOR );
			name.setPos( 40, 0 );
			add( name );
			RenderedTextBlock lv = PixelScene.renderTextBlock( (b != null && b.stars > 0 ? Messages.get( WndTamer.class, "stars", b.stars ) + "  " : "")
					+ Messages.get( WndTamer.class, "lv", b == null ? 1 : b.level )
					+ (b != null && b.level < TamerPartner.MAX_LEVEL && b.level >= TamerPartner.levelCap() ? " " + Messages.get( WndTamer.class, "capped" ) : "")
					+ "  " + (out ? Messages.get( WndTamer.class, "out" ) : (cap.canSummon( m ) ? Messages.get( WndTamer.class, cap instanceof com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonVault ? "vault_in" : "in" ) : Messages.get( WndTamer.class, "resting" ))), 6 );
			lv.hardlight( 0x9FE0FF );
			lv.setPos( 40, name.bottom() + 1 );
			add( lv );
			//체력·경험치 막대 (숫자는 오른쪽)
			float bw = W - 40;
			RenderedTextBlock ht = PixelScene.renderTextBlock( Messages.get( WndTamer.class, "hp", m.HP, m.HT ), 6 );
			//상태 글과 체력 숫자가 겹치면 체력 숫자를 한 줄 아래로
			boolean htBelow = lv.right() + 4 > W - ht.width();
			ht.setPos( W - ht.width(), htBelow ? lv.bottom() + 1 : lv.top() );
			add( ht );
			float by = (htBelow ? ht.bottom() : lv.bottom()) + 2;
			float hr = m.HT <= 0 ? 0 : m.HP / (float) m.HT;
			bar( this, 40, by, bw, 4, hr, hpColor( hr ), 0x3A1010 );
			float er = b == null || b.level >= TamerPartner.MAX_LEVEL ? 1f : b.exp / (float) TamerPartner.expToLevel( b.level );
			bar( this, 40, by + 6, bw, 3, er, 0x60B8FF, 0x101A30 );
			RenderedTextBlock et = PixelScene.renderTextBlock( b == null || b.level >= TamerPartner.MAX_LEVEL ? Messages.get( WndTamer.class, "exp_max" )
					: Messages.get( WndTamer.class, "exp", b.exp, TamerPartner.expToLevel( b.level ) ), 6 );
			et.hardlight( 0x9FC8FF );
			et.setPos( W - et.width(), by + 11 );
			add( et );

			float y = Math.max( 38, et.bottom() ) + 4;
			TamerPartner.Kind kind = TamerPartner.kindOf( m );
			RenderedTextBlock kt = PixelScene.renderTextBlock( Messages.get( WndTamer.class, "kind_" + kind.name().toLowerCase() )
					+ "  " + Messages.get( WndTamer.class, "growth_" + kind.name().toLowerCase() ), 6 );
			kt.maxWidth( W );
			kt.hardlight( kindColor( kind ) );
			kt.setPos( 0, y );
			add( kt );
			y = kt.bottom() + 3;
			RenderedTextBlock st = PixelScene.renderTextBlock( stats( m ), 6 );
			st.maxWidth( W );
			st.setPos( 0, y );
			add( st );
			y = st.bottom() + 5;

			//석상이 들고 있던 무기·갑옷과 그 장비 보너스 (아이콘을 누르면 장비 정보)
			if (b != null && (b.gearWeapon() != null || b.gearArmor() != null)){
				y = st.bottom() + 3;
				RenderedTextBlock gh = PixelScene.renderTextBlock( Messages.get( WndTamer.class, "gear_head" ), 6 );
				gh.hardlight( TITLE_COLOR );
				gh.setPos( 0, y );
				add( gh );
				y = gh.bottom() + 2;
				String ench = "", glyph = "";
				if (b.gearWeapon() != null && b.gearWeapon().enchantment != null){
					ench = "\n" + Messages.get( WndTamer.class, "gear_ench", Messages.titleCase( b.gearWeapon().enchantment.name() ), b.gearWeapon().enchantment.desc() );
				}
				if (b.gearArmor() != null && b.gearArmor().glyph != null){
					glyph = "\n" + Messages.get( WndTamer.class, "gear_glyph", Messages.titleCase( b.gearArmor().glyph.name() ), b.gearArmor().glyph.desc() );
				}
				y = gearRow( this, b.gearWeapon(), Messages.get( WndTamer.class, "gear_weapon", b.gearDmgPct(), b.gearAcc() ) + ench, W, y );
				y = gearRow( this, b.gearArmor(), Messages.get( WndTamer.class, "gear_armor", b.gearDR(), b.gearEva() ) + glyph, W, y );
				if (!ench.isEmpty() || !glyph.isEmpty()){
					RenderedTextBlock gp = PixelScene.renderTextBlock( Messages.get( WndTamer.class, "gear_proc", Math.round( TamerPartner.gearProcBonus( m ) * 100 ) ), 6 );
					gp.maxWidth( W );
					gp.setPos( 0, y );
					add( gp );
					y = gp.bottom() + 2;
				}
				y += 3;
			}

			//기술 칸
			int slots = b == null ? 1 : TamerPartner.skillSlots( b.level );
			RenderedTextBlock sh = PixelScene.renderTextBlock( Messages.get( WndTamer.class, "skills_head", b == null ? 0 : b.skills.size(), slots, b == null ? 0 : b.tp ), 6 );
			sh.hardlight( TITLE_COLOR );
			sh.setPos( 0, y );
			add( sh );
			y = sh.bottom() + 3;
			ArrayList<TamerPartner.Skill> all = new ArrayList<>();
			if (b != null && b.exclusive != null) all.add( b.exclusive );
			if (b != null) all.addAll( b.skills );
			//칸: 18x18, 한 줄에 다 안 들어가면 다음 줄로
			final int BOX = 18, STEP = 20;
			float x = 0;
			for (final TamerPartner.Skill k : all){
				if (x + BOX > W){ x = 0; y += STEP; }
				ColorBlock under = new ColorBlock( BOX, BOX, k.exclusive ? 0x44FFD84A : (k.unique ? 0x44FFB0FF : 0x33FFFFFF) );
				under.x = x; under.y = y; add( under );
				Image icon = skillIcon( k, true );
				if (b.cooldown( k ) > 0) icon.alpha( 0.4f );
				IconButton ib = new IconButton( icon ){
					@Override
					protected void onClick(){ showSkill( k, b, m ); }
				};
				ib.setRect( x, y, BOX, BOX );
				add( ib );
				x += STEP;
			}
			//빈 기술 칸·잠긴 칸 (최대 5칸: 처음 2칸, 레벨 8·15·22)
			for (int i = b == null ? 0 : b.skills.size(); i < 5; i++){
				if (x + BOX > W){ x = 0; y += STEP; }
				boolean open = i < slots;
				ColorBlock box = new ColorBlock( BOX, BOX, open ? 0x22FFFFFF : 0x11000000 ); box.x = x; box.y = y; add( box );
				int unlock = i < 2 ? 1 : (i == 2 ? 8 : (i == 3 ? 15 : 22));
				RenderedTextBlock t = PixelScene.renderTextBlock( open ? "+" : Messages.get( WndTamer.class, "locked", unlock ), 6 );
				t.hardlight( open ? 0x80FF80 : 0x666666 );
				t.setPos( x + (BOX - t.width()) / 2f, y + (BOX - t.height()) / 2f );
				add( t );
				x += STEP;
			}
			//기술 이름
			y += STEP + 2;
			if (!all.isEmpty()){
				ArrayList<String> names = new ArrayList<>();
				for (TamerPartner.Skill k : all) names.add( (k.exclusive ? "★" : "") + k.title() );
				RenderedTextBlock nt = PixelScene.renderTextBlock( String.join( ", ", names ), 6 );
				nt.maxWidth( W );
				nt.hardlight( 0xCCCCCC );
				nt.setPos( 0, y );
				add( nt );
				y = nt.bottom() + 1;
			}
			RenderedTextBlock tip = PixelScene.renderTextBlock( Messages.get( WndTamer.class, "skill_tip" ), 6 );
			tip.maxWidth( W ); tip.hardlight( 0x888888 ); tip.setPos( 0, y ); add( tip );
			y = tip.bottom() + 5;

			//단추
			RedButton b1 = new RedButton( out ? Messages.get( WndTamer.class, cap instanceof com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonVault ? "vault_recall" : "recall" ) : Messages.get( WndTamer.class, "summon" ) ){
				@Override
				protected void onClick(){
					hide();
					if (out) cap.recall( m ); else cap.summon( m );
				}
			};
			b1.enable( out || cap.canSummon( m ) );
			final boolean legend = com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.LegendVoice.isLegend( m );
			b1.setRect( 0, y, legend ? (W - 2) / 2f : W, 18 );
			add( b1 );
			//5성 전설: 전용 창 (배경 이야기·말 걸기)
			if (legend){
				RedButton story = new RedButton( Messages.get( com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.LegendVoice.class, "story" ) ){
					@Override
					protected void onClick(){
						GameScene.show( new WndLegend( m ) );
					}
				};
				story.textColor( 0xFFD84A );
				story.setRect( (W + 2) / 2f, y, (W - 2) / 2f, 18 );
				add( story );
			}
			y = b1.bottom() + 2;
			//고유 액티브 기술: 나와 있을 때 테이머가 직접 씀 (영웅 1턴)
			if (b != null){
				final TamerPartner.Active act = TamerPartner.activeOf( m );
				final boolean ready = out && b.activeReady() && Dungeon.hero.ready;
				String label = Messages.get( WndTamer.class, "active", act.title() )
						+ (b.activeCd > 0 ? " " + Messages.get( WndTamer.class, "active_cd", b.activeCd ) : "");
				RedButton ab = new RedButton( label ){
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
				ab.setRect( 0, y, W - 18, 18 );
				add( ab );
				IconButton info = new IconButton( Icons.get( Icons.INFO ) ){
					@Override
					protected void onClick(){
						GameScene.show( new WndMessage( "_" + act.title() + "_\n\n" + act.desc() ) );
					}
				};
				info.setRect( W - 16, y + 1, 16, 16 );
				add( info );
				y = ab.bottom() + 2;
			}
			RedButton b2 = new RedButton( Messages.get( WndTamer.class, "teach" ) + (b != null && b.tp > 0 ? " (" + b.tp + ")" : "") ){
				@Override
				protected void onClick(){
					hide();
					GameScene.show( new WndTeach( cap, m ) );
				}
			};
			b2.setRect( 0, y, (W - 2) / 2f, 18 );
			if (b != null && b.tp > 0) b2.textColor( 0x80FF80 );
			add( b2 );
			RedButton b3 = new RedButton( Messages.get( WndTamer.class, "release" ) ){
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
			b3.setRect( b2.right() + 2, y, (W - 2) / 2f, 18 );
			add( b3 );
			RedButton back = new RedButton( Messages.get( WndTamer.class, "back" ) ){
				@Override
				protected void onClick(){
					hide();
					GameScene.show( WndTamer.open( cap ) );
				}
			};
			float evoY = b3.bottom() + 2;
			//진화: 정해진 레벨에 닿은 몬스터만
			TamerPartner.Evolution ev = TamerPartner.evolutionOf( m );
			if (ev != null){
				final boolean ready = TamerPartner.canEvolve( m );
				final String toName = Messages.get( ev.to, "name" );
				RedButton evo = new RedButton( ready ? Messages.get( WndTamer.class, "evolve", toName )
						: Messages.get( WndTamer.class, "evolve_lv", toName, ev.level ) ){
					@Override
					protected void onClick(){
						GameScene.show( new WndOptions( Messages.titleCase( m.name() ),
								Messages.get( WndTamer.class, "evolve_confirm", m.name(), toName ),
								Messages.get( WndTamer.class, "evolve_yes" ), Messages.get( WndTamer.class, "release_no" ) ){
							@Override
							protected void onSelect( int i ){
								if (i == 0){
									WndPartner.this.hide();
									cap.evolve( m );
								}
							}
						} );
					}
				};
				evo.enable( ready );
				if (ready) evo.textColor( 0xFFE070 );
				evo.setRect( 0, evoY, W, 18 );
				add( evo );
				evoY = evo.bottom() + 2;
			}
			final boolean canEvo = !com.shatteredpixel.shatteredpixeldungeon.items.summoner.Summoning.evolutions( m, b.stars ).isEmpty();
			//모드: 소환사의 소환수 승급 (같은 별끼리 합침)
			if (com.shatteredpixel.shatteredpixeldungeon.items.summoner.Summoning.canAscend( m )){
				final int curStars = b.stars;
				RedButton asc = new RedButton( Messages.get( WndTamer.class, "ascend", curStars, curStars + 1 ) ){
					@Override
					protected void onClick(){
						ascendMenu( cap, m, WndPartner.this );
					}
				};
				asc.textColor( 0xFFE070 );
				asc.setRect( 0, evoY, canEvo ? (W - 2) / 2f : W, 18 );
				add( asc );
				if (!canEvo) evoY = asc.bottom() + 2;
			}
			//모드: 별이 오른 소환수는 같은 계통의 상위 종으로 진화
			if (canEvo){
				boolean half = com.shatteredpixel.shatteredpixeldungeon.items.summoner.Summoning.canAscend( m );
				RedButton evo = new RedButton( Messages.get( WndTamer.class, "sm_evolve" ) ){
					@Override
					protected void onClick(){
						evolveMenu( cap, m, WndPartner.this );
					}
				};
				evo.textColor( 0x90F0C0 );
				evo.setRect( half ? (W - 2) / 2f + 2 : 0, evoY, half ? (W - 2) / 2f : W, 18 );
				add( evo );
				evoY = evo.bottom() + 2;
			}
			//모드: 소환수 역소환 (4성 이하 → 시공의 결정)
			if (com.shatteredpixel.shatteredpixeldungeon.items.summoner.Summoning.canUnsummon( m )){
				RedButton un = new RedButton( Messages.get( WndTamer.class, "unsummon", b.stars ) ){
					@Override
					protected void onClick(){
						unsummonOne( cap, m, WndPartner.this );
					}
				};
				un.textColor( 0xA0C8FF );
				un.setRect( 0, evoY, W, 18 );
				add( un );
				evoY = un.bottom() + 2;
			}
			back.setRect( 0, evoY, W, 16 );
			add( back );
			resize( W, (int) back.bottom() );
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

	static float gearRow( Window w, final com.shatteredpixel.shatteredpixeldungeon.items.Item it, String bonus, int W, float y ){
			if (it == null) return y;
			IconButton ib = new IconButton( new com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite( it ) ){
				@Override
				protected void onClick(){
					GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoItem( it ) );
				}
			};
			ib.setRect( 0, y, 16, 16 );
			w.add( ib );
			RenderedTextBlock t = PixelScene.renderTextBlock( "_" + it.title() + "_\n" + bonus, 6 );
			t.maxWidth( W - 19 );
			t.setPos( 19, y + 1 );
			w.add( t );
			return Math.max( y + 16, t.bottom() ) + 2;
		}

	public static String stats( Mob m ){
		TamerPartner.Bond b = m.buff( TamerPartner.Bond.class );
		if (b == null) return "";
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
		return Messages.get( WndTamer.class, "stats",
				Math.round( Math.max( 0, dmin ) * mul ), Math.round( dmax * mul ),
				Math.max( 1, acc + b.accBonus() ),
				Math.max( 0, eva ),
				drmax + b.drBonus() );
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
			int W = width();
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
			RedButton tabU = new RedButton( Messages.get( WndTamer.class, "tab_unique" ) + (canLearnIn( m, false ) ? " +" : "") ){
				@Override
				protected void onClick(){ hide(); GameScene.show( new WndTeach( cap, m, false, picked ) ); }
			};
			RedButton tabG = new RedButton( Messages.get( WndTamer.class, "tab_" + kind.name().toLowerCase() ) + (canLearnIn( m, true ) ? " +" : "") ){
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
			ArrayList<TamerPartner.Skill> list = new ArrayList<>();
			if (general){
				//유형(계통) 기술: 배울 수 있는 것 가운데 고유 기술이 아닌 것 (소환수는 계통 공용 기술)
				for (TamerPartner.Skill k : TamerPartner.learnable( m )) if (!k.unique) list.add( k );
			}
			else java.util.Collections.addAll( list, TamerPartner.speciesOf( m ).uniques );
			for (final TamerPartner.Skill s : list){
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
				ColorBlock rb = new ColorBlock( W, 18, rc ); rb.x = 0; rb.y = y; add( rb );
				if (sel){
					ColorBlock edge = new ColorBlock( 2, 18, 0xFF80C0FF ); edge.x = 0; edge.y = y; add( edge );
				}
				row.setRect( 0, y, W, 18 );
				add( row );
				Image ic = skillIcon( s, true );
				ic.x = 1; ic.y = y + 1;
				if (!can && !known) ic.alpha( 0.4f );
				add( ic );
				RenderedTextBlock n = PixelScene.renderTextBlock( (sel ? "> " : "") + s.title(), 6 );
				n.hardlight( known ? 0x80FF80 : sel ? 0xA8D8FF : (can ? (s.unique ? 0xFFC8FF : 0xFFFFFF) : 0x777777) );
				n.setPos( 20, y + 2 );
				add( n );
				RenderedTextBlock r = PixelScene.renderTextBlock( known ? Messages.get( WndTamer.class, "known" )
						: Messages.get( WndTamer.class, "req", lv, cost ), 6 );
				r.hardlight( known ? 0x80FF80 : sel ? 0xA8D8FF : (b.level >= lv ? (pickable ? 0xFFE070 : 0xFF9060) : 0x777777) );
				r.setPos( W - r.width() - 2, y + 2 );
				add( r );
				RenderedTextBlock sd = PixelScene.renderTextBlock( s.shortDesc(), 5 );
				sd.hardlight( 0xAAAAAA );
				sd.setPos( 20, y + 10 );
				add( sd );
				y += 20;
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
