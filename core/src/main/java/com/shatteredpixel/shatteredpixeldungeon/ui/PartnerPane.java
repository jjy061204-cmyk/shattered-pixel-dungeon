/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 테이머 전용 동료 표시줄 (화면 왼쪽 위, 영웅 상태 아래)
 *  - 나와 있는 동료: 얼굴(몬스터 그림) · 레벨 · 체력 막대 · 경험치 막대 · 기술 아이콘(재사용 대기 중이면 어둡게)
 *  - 나와 있는 동료가 없으면 캡슐 그림과 담긴 수, 포획할 기운이 보이면 반짝임
 *  - 누르면 동료 창(나와 있으면 그 동료, 없으면 캡슐), 길게 누르면 캡슐 창
 */

package com.shatteredpixel.shatteredpixeldungeon.ui;

import com.shatteredpixel.shatteredpixeldungeon.Chrome;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.TamerPartner;
import com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndTamer;
import com.watabou.noosa.BitmapText;
import com.watabou.noosa.ColorBlock;
import com.watabou.noosa.Game;
import com.watabou.noosa.NinePatch;

import java.util.ArrayList;

public class PartnerPane extends Button {

	public static final int WIDTH = 58, HEIGHT = 27;

	private NinePatch bg;
	private ColorBlock frameBg;
	private CharSprite portrait;
	private ItemSprite capsule;
	private int capImage = ItemSpriteSheet.TAMING_CAPSULE;   //소환사는 보관함 그림
	private BitmapText lvl, count;
	private ColorBlock hpBg, hp, expBg, exp;
	private final ArrayList<com.watabou.noosa.Image> icons = new ArrayList<>();
	private final ArrayList<TamerPartner.Skill> iconSkills = new ArrayList<>();

	private Mob shown = null;
	private boolean showingCapsule = false;
	private float timer = 0, glow = 0;

	@Override
	protected void createChildren(){
		super.createChildren();
		bg = Chrome.get( Chrome.Type.TOAST_TR );
		add( bg );
		frameBg = new ColorBlock( 18, 18, 0xFF1A1418 );
		add( frameBg );
		hpBg = new ColorBlock( 1, 2, 0xFF3A1010 ); add( hpBg );
		hp = new ColorBlock( 1, 2, 0xFFFFFFFF ); hp.hardlight( 0x60D040 ); add( hp );
		expBg = new ColorBlock( 1, 1, 0xFF101A30 ); add( expBg );
		exp = new ColorBlock( 1, 1, 0xFF60B8FF ); add( exp );
		lvl = new BitmapText( PixelScene.pixelFont ); add( lvl );
		count = new BitmapText( PixelScene.pixelFont ); add( count );
		capsule = new ItemSprite( ItemSpriteSheet.TAMING_CAPSULE );
		add( capsule );
	}

	@Override
	protected void layout(){
		super.layout();
		bg.x = x; bg.y = y; bg.size( width, height );
		frameBg.x = x + 3; frameBg.y = y + 3; frameBg.size( 20, 20 );
		float bx = x + 25, bw = width - 28;
		lvl.x = bx; lvl.y = y + 3;
		hpBg.x = bx; hpBg.y = y + 10; hpBg.size( bw, 2 );
		expBg.x = bx; expBg.y = y + 13; expBg.size( bw, 1 );
		count.x = bx; count.y = y + 3;
		capsule.x = frameBg.x + (20 - capsule.width()) / 2f;
		capsule.y = frameBg.y + (20 - capsule.height()) / 2f;
		placePortrait();
		placeIcons();
		refresh();
	}

	private void placePortrait(){
		if (portrait == null) return;
		float s = Math.min( 1f, Math.min( 18f / portrait.width, 18f / portrait.height ) );
		portrait.scale.set( s );
		portrait.x = frameBg.x + (20 - portrait.width * s) / 2f;
		portrait.y = frameBg.y + 20 - portrait.height * s - 1;
		PixelScene.align( portrait );
	}

	private void placeIcons(){
		float ix = x + 25;
		for (com.watabou.noosa.Image i : icons){
			i.x = ix; i.y = y + 16;
			ix += 8;
		}
	}

	private void rebuild( Mob p ){
		if (portrait != null){ portrait.killAndErase(); portrait = null; }
		for (com.watabou.noosa.Image i : icons) i.killAndErase();
		icons.clear(); iconSkills.clear();
		shown = p;
		if (p != null){
			portrait = p.sprite();
			portrait.idle();
			add( portrait );
			TamerPartner.Bond b = p.buff( TamerPartner.Bond.class );
			if (b != null){
				//전용 기술 → 재사용 대기가 있는 기술 → 늘 켜진 기술 순 (4개까지)
				if (b.exclusive != null) iconSkills.add( b.exclusive );
				for (TamerPartner.Skill s : b.skills) if (s.cd > 0) iconSkills.add( s );
				for (TamerPartner.Skill s : b.skills) if (s.cd <= 0) iconSkills.add( s );
			}
			for (TamerPartner.Skill s : iconSkills){
				if (icons.size() >= 4) break;
				com.watabou.noosa.Image i = com.shatteredpixel.shatteredpixeldungeon.windows.WndTamer.skillIcon( s, false );
				icons.add( i );
				add( i );
			}
		}
		layout();
	}

	private void refresh(){
		TamingCapsule cap = TamingCapsule.get();
		Mob p = TamerPartner.activePartner();
		TamerPartner.Bond b = p == null ? null : p.buff( TamerPartner.Bond.class );
		boolean out = b != null;
		capsule.visible = !out;
		count.visible = !out;
		lvl.visible = out;
		hp.visible = hpBg.visible = exp.visible = expBg.visible = out;
		float bw = width - 28;
		if (out){
			//무리 지휘관: 함께 나와 있는 다른 동료 수
			int others = TamerPartner.activePartners().size() - 1;
			lvl.text( Messages.get( PartnerPane.class, "lv", b.level ) + (others > 0 ? " +" + others : "") );
			lvl.measure();
			lvl.hardlight( 0xFFFFFF );
			float hr = p.HT <= 0 ? 0 : Math.max( 0, Math.min( 1, p.HP / (float) p.HT ) );
			hp.x = hpBg.x; hp.y = hpBg.y; hp.size( Math.max( 0, bw * hr ), 2 );
			hp.hardlight( hr > 0.5f ? 0x60D040 : hr > 0.25f ? 0xE0B030 : 0xE04030 );
			float er = b.level >= TamerPartner.MAX_LEVEL ? 1f : b.exp / (float) TamerPartner.expToLevel( b.level );
			exp.x = expBg.x; exp.y = expBg.y; exp.size( Math.max( 0, bw * er ), 1 );
			for (int k = 0; k < icons.size(); k++){
				int cd = b.cooldown( iconSkills.get( k ) );
				icons.get( k ).alpha( cd > 0 ? 0.35f : 1f );
			}
		} else if (cap != null){
			count.text( cap.status() );
			if (capImage != cap.image){ capImage = cap.image; capsule.view( cap.image, null ); }
			count.measure();
			boolean hint = TamingCapsule.anyRemnant() || TamingCapsule.anyWeakened();
			count.hardlight( hint ? 0xFFE070 : 0xCCCCCC );
			capsule.alpha( hint ? 0.6f + 0.4f * (float) Math.abs( Math.sin( glow * 4 ) ) : 1f );
		}
	}

	@Override
	public void update(){
		super.update();
		TamingCapsule cap = Dungeon.hero == null ? null : TamingCapsule.get();
		//소환사는 SummonPane이 대신 보여 줌
		visible = cap != null && !(cap instanceof com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonVault);
		hotArea.active = visible;
		if (!visible) return;
		glow += Game.elapsed;
		timer -= Game.elapsed;
		Mob p = TamerPartner.activePartner();
		if (p != shown || (p == null) != showingCapsule){
			showingCapsule = p == null;
			rebuild( p );
		} else if (timer <= 0){
			timer = 0.1f;
			if (p != null){
				TamerPartner.Bond b = p.buff( TamerPartner.Bond.class );
				int n = b == null ? 0 : (b.exclusive != null ? 1 : 0) + b.skills.size();
				if (n != iconSkills.size()) rebuild( p );
			}
			refresh();
		} else if (shown == null){
			refresh();
		}
	}

	@Override
	protected void onClick(){
		TamingCapsule cap = TamingCapsule.get();
		if (cap == null) return;
		Mob p = TamerPartner.activePartner();
		if (p != null && TamerPartner.activePartners().size() == 1) GameScene.show( new WndTamer.WndPartner( cap, p ) );
		else GameScene.show( WndTamer.open( cap ) );
	}

	@Override
	protected boolean onLongClick(){
		TamingCapsule cap = TamingCapsule.get();
		if (cap == null) return false;
		GameScene.show( WndTamer.open( cap ) );
		return true;
	}

	@Override
	protected String hoverText(){
		return Messages.get( PartnerPane.class, "hover" );
	}
}
