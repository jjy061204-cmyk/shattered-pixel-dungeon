/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 소환사 전용 소환수 표시줄 (12-22 아침) — 테이머의 PartnerPane 대신, 화면 왼쪽 위 영웅 상태 아래
 *  - 첫 줄: 소환서 아이콘 + 나와 있는 수/꺼낼 수 있는 수 (누르면 소환서 펼치기)
 *  - 나와 있는 소환수마다 한 줄: 얼굴 · 별 · 레벨 · 체력 막대 (+ 이차원 강림 중이면 보랏빛)
 *    배울 수 있는 기술이 있으면 초록 '+' 배지가 반짝임
 *  - 줄을 누르면 그 소환수 창, 배지가 있을 때 길게 누르거나 배지를 누르면 바로 '지금 배울 수 있는 기술' 창
 *  그림: interfaces/summon_ui.png (tools/art-src/summoner/summon_ui.py)
 */

package com.shatteredpixel.shatteredpixeldungeon.ui;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.TamerPartner;
import com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule;
import com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonTome;
import com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonVault;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndSummonBook;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndTamer;
import com.watabou.noosa.BitmapText;
import com.watabou.noosa.ColorBlock;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.noosa.NinePatch;
import com.watabou.noosa.ui.Component;

import java.util.ArrayList;

public class SummonPane extends Component {

	public static final String UI = "interfaces/summon_ui.png";
	public static final int WIDTH = 62, ROW_H = 16, HEAD_H = 12;

	public static NinePatch rowPatch(){ return new NinePatch( UI, 0, 0, 16, 16, 4 ); }
	//소환사 창 테두리 (Window가 이 틀을 보고 안의 단추도 남빛으로 바꿈)
	public static class Frame extends NinePatch {
		public Frame(){ super( UI, 16, 0, 32, 32, 9 ); }
	}
	public static NinePatch windowChrome(){ return new Frame(); }
	public static Image badge(){ Image i = new Image( UI ); i.frame( 48, 0, 8, 8 ); return i; }
	public static Image bookIcon(){ Image i = new Image( UI ); i.frame( 56, 0, 8, 8 ); return i; }
	public static Image star(){ Image i = new Image( UI ); i.frame( 48, 8, 5, 5 ); return i; }

	//지금 배울 수 있는 기술이 있는지 (레벨·점수가 되고 아직 모르는 것)
	public static boolean canLearn( Mob m ){
		TamerPartner.Bond b = m.buff( TamerPartner.Bond.class );
		if (b == null) return false;
		//기술 칸이 다 찼으면 배지를 띄우지 않음 (바꿔 배우기는 소환수 창에서)
		if (b.skills.size() >= TamerPartner.skillSlots( b.level )) return false;
		for (TamerPartner.Skill s : TamerPartner.learnable( m )){
			if (b.skills.contains( s )) continue;
			if (b.level >= TamerPartner.learnLevel( m, s ) && b.tp >= TamerPartner.learnCost( m, s )) return true;
		}
		return false;
	}

	private Head head;
	private final ArrayList<Row> rows = new ArrayList<>();
	private final ArrayList<Mob> shownList = new ArrayList<>();
	private float timer = 0, glow = 0;

	@Override
	protected void createChildren(){
		head = new Head();
		add( head );
	}

	@Override
	protected void layout(){
		head.setRect( x, y, 34, HEAD_H );
		float yy = head.bottom() + 1;
		for (Row r : rows){
			r.setRect( x, yy, WIDTH, ROW_H );
			yy += ROW_H + 1;
		}
		height = yy - y;
	}

	public static boolean active(){
		return Dungeon.hero != null && TamingCapsule.get() instanceof SummonVault;
	}

	@Override
	public void update(){
		visible = active();
		head.setActive( visible );
		for (Row r : rows){ r.setActive( visible ); if (!visible) r.badge.show( false ); }
		if (!visible){ super.update(); return; }
		glow += Game.elapsed;
		ArrayList<Mob> now = TamerPartner.activePartners();
		if (!now.equals( shownList )){
			shownList.clear();
			shownList.addAll( now );
			for (Row r : rows){ r.badge.killAndErase(); r.killAndErase(); }
			rows.clear();
			for (Mob m : now){
				Row r = new Row( m );
				rows.add( r );
				add( r );
				add( r.badge );
			}
			layout();
		}
		timer -= Game.elapsed;
		if (timer <= 0){
			timer = 0.1f;
			head.refresh();
			for (Row r : rows) r.refresh();
		}
		for (Row r : rows) r.pulse( glow );
		super.update();
	}

	// ── 첫 줄: 소환서
	private static class Head extends Button {
		private NinePatch bg;
		private Image icon;
		private BitmapText txt;

		@Override
		protected void createChildren(){
			super.createChildren();
			bg = rowPatch(); add( bg );
			icon = bookIcon(); add( icon );
			txt = new BitmapText( PixelScene.pixelFont ); add( txt );
		}

		void setActive( boolean on ){ visible = on; hotArea.active = on; }

		@Override
		protected void layout(){
			super.layout();
			bg.x = x; bg.y = y; bg.size( width, height );
			icon.x = x + 3; icon.y = y + 2;
			txt.x = x + 13; txt.y = y + 3;
			PixelScene.align( txt );
		}

		void refresh(){
			txt.text( TamerPartner.activePartners().size() + "/" + TamerPartner.maxOut() );
			txt.measure();
			SummonTome t = SummonTome.held( Dungeon.hero );
			boolean ready = t != null && ((t.level() >= SummonTome.SKILL_LVL && t.skillCd <= 0) || (t.level() >= SummonTome.ULT_LVL && t.ultCd <= 0));
			txt.hardlight( ready ? 0xD8C8FF : 0xB8C4F0 );
		}

		@Override
		protected void onClick(){
			TamingCapsule cap = TamingCapsule.get();
			if (cap != null) GameScene.show( new WndSummonBook( cap ) );
		}

		@Override
		protected String hoverText(){
			return Messages.get( SummonPane.class, "head" );
		}
	}

	// ── 줄 오른쪽의 '배울 기술 있음' 배지 (누르면 바로 '지금 배울 수 있는 기술')
	private static class LearnButton extends Button {
		final Mob m;
		Image icon;
		LearnButton( Mob m ){ super(); this.m = m; }
		@Override
		protected void createChildren(){
			super.createChildren();
			icon = badge(); add( icon );
		}
		@Override
		protected void layout(){
			super.layout();
			icon.x = x + 2; icon.y = y + 2;
		}
		void show( boolean on ){ visible = on; hotArea.active = on; }
		@Override
		protected void onClick(){
			TamingCapsule cap = TamingCapsule.get();
			if (cap != null) GameScene.show( WndTamer.WndTeach.ready( cap, m ) );
		}
		@Override
		protected String hoverText(){
			return Messages.get( SummonPane.class, "learn" );
		}
	}

	// ── 소환수 한 줄
	private static class Row extends Button {
		final Mob m;
		private NinePatch bg;
		private CharSprite face;
		private BitmapText lvl;
		private ColorBlock hpBg, hp;
		final LearnButton badge;
		private final ArrayList<Image> stars = new ArrayList<>();
		private boolean learn = false;

		Row( Mob m ){
			super();
			this.m = m;
			badge = new LearnButton( m );
			face = m.sprite();
			face.idle();
			add( face );
			TamerPartner.Bond b = m.buff( TamerPartner.Bond.class );
			int n = b == null ? 0 : Math.min( 5, b.stars );
			for (int i = 0; i < n; i++){ Image s = star(); stars.add( s ); add( s ); }
		}

		@Override
		protected void createChildren(){
			super.createChildren();
			bg = rowPatch(); add( bg );
			lvl = new BitmapText( PixelScene.pixelFont ); add( lvl );
			hpBg = new ColorBlock( 1, 2, 0xFF2A1020 ); add( hpBg );
			hp = new ColorBlock( 1, 2, 0xFFFFFFFF ); add( hp );
		}

		void setActive( boolean on ){ visible = on; hotArea.active = on; }

		@Override
		protected void layout(){
			super.layout();
			bg.x = x; bg.y = y; bg.size( width, height );
			if (face != null){
				float s = Math.min( 1f, com.shatteredpixel.shatteredpixeldungeon.sprites.SummonSprite.fit( face, 12f ) );
				face.scale.set( s );
				face.x = x + 2 + (12 - face.width * s) / 2f;
				face.y = y + 2 + 12 - face.height * s;
				PixelScene.align( face );
			}
			float sx = x + 16;
			for (Image s : stars){ s.x = sx; s.y = y + 2; sx += 4; }
			lvl.x = x + 18 + 4 * Math.max( 1, stars.size() ); lvl.y = y + 2;
			hpBg.x = x + 16; hpBg.y = y + 10; hpBg.size( width - 19, 2 );
			badge.setRect( x + width + 1, y + 2, 12, 12 );
		}

		void refresh(){
			TamerPartner.Bond b = m.buff( TamerPartner.Bond.class );
			lvl.text( b == null ? "" : String.valueOf( b.level ) );
			lvl.measure();
			boolean advent = m.buff( SummonTome.Advent.class ) != null;
			lvl.hardlight( advent ? 0xD0A0FF : 0xE0E4FF );
			float r = m.HT <= 0 ? 0 : Math.max( 0, Math.min( 1, m.HP / (float) m.HT ) );
			hp.x = hpBg.x; hp.y = hpBg.y; hp.size( Math.max( 0, (width - 19) * r ), 2 );   //hpBg.width는 바탕 그림 한 칸의 너비(1)라 막대가 늘 한 칸만 보였음
			hp.hardlight( advent ? 0xB070FF : r > 0.5f ? 0x60D040 : r > 0.25f ? 0xE0B030 : 0xE04030 );
			learn = canLearn( m );
			badge.show( learn && visible );
		}

		void pulse( float t ){
			if (learn) badge.icon.alpha( 0.55f + 0.45f * (float) Math.abs( Math.sin( t * 3 ) ) );
		}

		@Override
		protected void onClick(){
			TamingCapsule cap = TamingCapsule.get();
			if (cap != null) GameScene.show( new WndTamer.WndPartner( cap, m ) );
		}

		@Override
		protected boolean onLongClick(){
			TamingCapsule cap = TamingCapsule.get();
			if (cap == null) return false;
			GameScene.show( learn ? WndTamer.WndTeach.ready( cap, m ) : new WndTamer.WndTeach( cap, m ) );
			return true;
		}

		@Override
		protected String hoverText(){
			return Messages.titleCase( m.name() );
		}
	}
}
