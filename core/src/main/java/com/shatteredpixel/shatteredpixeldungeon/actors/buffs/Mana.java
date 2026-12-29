/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 어나더 마법사 '마도사'의 마나 (12-25): 마법을 쓰는 밑천. 레벨이 오르면 최대치가 늘고, 턴마다 조금씩 참
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.buffs;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.Statistics;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.MagusTalents;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageGrand;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.School;
import com.shatteredpixel.shatteredpixeldungeon.effects.MageFX;
import com.shatteredpixel.shatteredpixeldungeon.items.ArcaneTome;
import com.shatteredpixel.shatteredpixeldungeon.items.rings.RingOfEnergy;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.ui.ActionIndicator;
import com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndMageSpells;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.watabou.noosa.BitmapText;
import com.watabou.noosa.Visual;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;

public class Mana extends Buff implements ActionIndicator.Action {

	{
		revivePersists = true;
	}

	//텅 빈 마나가 가득 차는 데 걸리는 턴 (레벨이 올라도 같음)
	public static final float FULL_TURNS = 110f;

	private float mana = 0;
	private int lastMax = 0;

	//빠른 시전에 등록한 마법 (화면의 행동 버튼)
	private MageSpell quick = MageSpell.MISSILE;

	//블링크를 다시 쓸 때까지 남은 턴
	public int blinkCd = 0;

	//처치한 보스의 수: 상급 마법을 여는 열쇠 (12-26). 지나온 층으로도 셈 — 예전 저장이거나 다른 길로 내려온 판
	private int bosses = 0;
	private int lastLvl = 0;     //레벨이 올라 새 마법을 익혔는지

	public static int bosses( Hero hero ){
		Mana m = of( hero );
		return m == null ? 0 : m.bosses;
	}

	//GameScene.bossSlain에서 부름
	public static void onBossSlain(){
		Hero hero = Dungeon.hero;
		Mana m = of( hero );
		if (m == null || Dungeon.depth % 5 != 0 || Dungeon.depth / 5 <= m.bosses) return;
		int before = m.bosses;
		m.bosses = Dungeon.depth / 5;
		String names = "";
		for (MageSpell s : MageSpell.ofSchool( School.of( hero ), true )) if (s.needBosses() > before && s.needBosses() <= m.bosses) names += (names.isEmpty() ? "" : ", ") + s.title();
		if (names.isEmpty()) return;
		GLog.p( Messages.get( Mana.class, "learned", names ) );
		if (hero.sprite != null) MageFX.circle( hero.sprite, School.of( hero ) );
		Sample.INSTANCE.play( Assets.Sounds.MASTERY );
	}

	public static Mana of( Hero hero ){
		return hero == null ? null : hero.buff( Mana.class );
	}

	public static int max( Hero hero ){
		return 16 + 4 * hero.lvl + MagusTalents.extraMana( hero );
	}

	public int max(){ return max( (Hero) target ); }
	public int current(){ return (int) mana; }

	//새 판을 시작할 때
	public void fill(){
		mana = lastMax = max();
	}

	//화면의 버튼과 퀵슬롯에 넣은 마법
	private static void redraw(){
		ActionIndicator.refresh();
		com.shatteredpixel.shatteredpixeldungeon.items.SkillSlot.refresh();
	}

	public void gain( float amount ){
		mana = Math.max( 0, Math.min( max(), mana + amount ) );
		redraw();
	}

	public boolean spendMana( int amount ){
		if (current() < amount) return false;
		mana -= amount;
		redraw();
		return true;
	}

	//마력 치환: 있는 만큼만 덜어 씀. 돌려줌: 실제로 쓴 마나
	public int drain( int amount ){
		int used = Math.min( current(), Math.max( 0, amount ) );
		mana -= used;
		redraw();
		return used;
	}

	@Override
	public boolean attachTo( Char target ){
		if (!super.attachTo( target )) return false;
		bare = ArcaneTome.equipped( (Hero) target ) == null;
		if (ready() != null) ActionIndicator.setAction( this );
		return true;
	}

	@Override
	public void detach(){
		super.detach();
		ActionIndicator.clearAction( this );
	}

	@Override
	public boolean act(){
		Hero hero = (Hero) target;
		int max = max();
		//레벨이 오르거나 특성을 찍으면 늘어난 만큼 바로 참
		if (lastMax > 0 && max > lastMax) mana += max - lastMax;
		lastMax = max;
		levelUp( hero );
		if (blinkCd > 0){
			blinkCd--;
			redraw();
		}
		bosses = Math.max( bosses, (Statistics.deepestFloor - 1) / 5 );
		if (mana < max && Regeneration.regenOn()){
			int before = current();
			mana = Math.min( max, mana + max / FULL_TURNS * RingOfEnergy.wandChargeMultiplier( hero ) * MagusTalents.regenMult( hero ) );
			if (current() != before) redraw();
		}
		mana = Math.min( mana, max );
		//월광학파: 달의 위상은 언제나 떠 있음
		com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageMoon.of( hero );
		checkButton();
		spend( TICK );
		return true;
	}

	//레벨이 올라 새로 익힌 마법을 알려 줌
	private void levelUp( Hero hero ){
		if (lastLvl > 0 && hero.lvl > lastLvl){
			String names = "";
			for (MageSpell s : MageSpell.values()) if (s.learned( hero ) && s.learnLevel() > lastLvl) names += (names.isEmpty() ? "" : ", ") + s.title();
			if (!names.isEmpty()){
				GLog.p( Messages.get( Mana.class, "learned", names ) );
				redraw();
			}
		}
		lastLvl = hero.lvl;
	}

	public MageSpell quick(){ return quick; }

	//대마법사가 새겨 둔 마법: 학파마다 기본 하나·상급 하나 (MageSpell.order)
	public final int[] low = MageGrand.LOW.clone(), high = MageGrand.HIGH.clone();

	//대마법사의 마법 창에서 마지막으로 펼쳐 본 학파
	private School tab = School.FIRE;
	public School tab(){ return tab; }
	public void setTab( School s ){
		tab = s;
		MageFX.preload( s );
	}

	//버튼이 지금 쏠 마법: 마도서를 장착하지 않았으면 스스로 쓸 수 있는 마법만 (등록한 것이 그렇지 않으면 매직 미사일)
	private MageSpell ready(){
		if (ArcaneTome.equipped( (Hero) target ) != null) return quick;
		return quick != null && MageCast.bare( quick ) ? quick : MageSpell.MISSILE;
	}

	//마도서를 장착하거나 벗으면 버튼을 다시 그림
	private boolean bare = false;
	private void checkButton(){
		boolean now = ArcaneTome.equipped( (Hero) target ) == null;
		if (now == bare) return;
		bare = now;
		if (ready() != null) ActionIndicator.setAction( this );
		else ActionIndicator.clearAction( this );
	}

	//테스터의 전직 변경: 다른 학파의 마법이 버튼에 남지 않게
	public void dropOther(){
		if (quick != null && !quick.owned( (Hero) target )) setQuick( MageSpell.MISSILE );
		com.shatteredpixel.shatteredpixeldungeon.items.SkillSlot.sweep( (Hero) target );
	}

	public void setQuick( MageSpell s ){
		if (quick == s){
			quick = null;
			if (ready() == null) ActionIndicator.clearAction( this );
		} else {
			quick = s;
			ActionIndicator.setAction( this );
		}
		ActionIndicator.refresh();
	}

	// ── 행동 버튼
	@Override
	public String actionName(){ return ready() == null ? null : ready().title(); }

	@Override
	public Visual primaryVisual(){ return ready() == null ? new HeroIcon( HeroIcon.NONE ) : ready().icon( false ); }

	@Override
	public Visual secondaryVisual(){
		BitmapText txt = new BitmapText( PixelScene.pixelFont );
		MageSpell s = ready();
		int cost = s == null ? 0 : s.cost( (Hero) target );
		boolean wait = s == MageSpell.BLINK && blinkCd > 0;
		txt.text( Integer.toString( wait ? blinkCd : cost ) );
		txt.hardlight( wait ? 0xAAAAAA : current() >= cost ? 0x9CE0FF : 0xFF6060 );
		txt.measure();
		return txt;
	}

	@Override
	public int indicatorColor(){ return 0x1C3C78; }

	@Override
	public void doAction(){
		//어떤 마법이든 겨누는 중이면 이 버튼으로 바로 발사
		if (MageCast.fireAimed()) return;
		if (ready() != null) MageCast.use( (Hero) target, ready() );
	}

	//길게 누르면 마법 창
	@Override
	public boolean doLongAction(){
		GameScene.show( new WndMageSpells( ArcaneTome.held( (Hero) target ), (Hero) target, false ) );
		return true;
	}

	private static final String MANA = "mana", LAST = "last_max", QUICK = "quick", BLINK = "blink_cd", BOSSES = "bosses";

	@Override
	public void storeInBundle( Bundle bundle ){
		super.storeInBundle( bundle );
		bundle.put( MANA, mana );
		bundle.put( LAST, lastMax );
		bundle.put( BLINK, blinkCd );
		bundle.put( BOSSES, bosses );
		bundle.put( "last_lvl", lastLvl );
		if (quick != null) bundle.put( QUICK, quick );
		bundle.put( "tab", tab.name() );
		bundle.put( "low", low );
		bundle.put( "high", high );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ){
		super.restoreFromBundle( bundle );
		mana = bundle.getFloat( MANA );
		lastMax = bundle.getInt( LAST );
		blinkCd = bundle.getInt( BLINK );
		bosses = bundle.getInt( BOSSES );
		lastLvl = bundle.getInt( "last_lvl" );
		if (MageGrand.named( bundle.getString( "tab" ) ) != null) tab = MageGrand.named( bundle.getString( "tab" ) );
		if (bundle.contains( "low" )){
			//학파가 나중에 늘어도 예전 저장의 짧은 표를 그대로 읽음
			int[] l = bundle.getIntArray( "low" ), g = bundle.getIntArray( "high" );
			System.arraycopy( l, 0, low, 0, Math.min( l.length, low.length ) );
			System.arraycopy( g, 0, high, 0, Math.min( g.length, high.length ) );
		}
		quick = bundle.contains( QUICK ) ? MageSpell.load( bundle.getString( QUICK ) ) : null;
	}
}
