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

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.MagusTalents;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell;
import com.shatteredpixel.shatteredpixeldungeon.items.ArcaneTome;
import com.shatteredpixel.shatteredpixeldungeon.items.rings.RingOfEnergy;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.ui.ActionIndicator;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndMageSpells;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.watabou.noosa.BitmapText;
import com.watabou.noosa.Visual;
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

	public void gain( float amount ){
		mana = Math.max( 0, Math.min( max(), mana + amount ) );
		ActionIndicator.refresh();
	}

	public boolean spendMana( int amount ){
		if (current() < amount) return false;
		mana -= amount;
		ActionIndicator.refresh();
		return true;
	}

	//마력 치환: 있는 만큼만 덜어 씀. 돌려줌: 실제로 쓴 마나
	public int drain( int amount ){
		int used = Math.min( current(), Math.max( 0, amount ) );
		mana -= used;
		ActionIndicator.refresh();
		return used;
	}

	@Override
	public boolean attachTo( Char target ){
		if (!super.attachTo( target )) return false;
		if (quick != null) ActionIndicator.setAction( this );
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
		for (int i = past.length - 1; i > 0; i--) past[i] = past[i - 1];
		past[0] = hero.HP;
		//레벨이 오르거나 특성을 찍으면 늘어난 만큼 바로 참
		if (lastMax > 0 && max > lastMax) mana += max - lastMax;
		lastMax = max;
		if (blinkCd > 0 && --blinkCd == 0) ActionIndicator.refresh();
		if (mana < max && Regeneration.regenOn()){
			int before = current();
			mana = Math.min( max, mana + max / FULL_TURNS * RingOfEnergy.wandChargeMultiplier( hero ) * MagusTalents.regenMult( hero ) );
			if (current() != before) ActionIndicator.refresh();
		}
		mana = Math.min( mana, max );
		spend( TICK );
		return true;
	}

	//지난 다섯 턴의 체력 (되감기)
	private final int[] past = new int[5];

	public int recentPeak(){
		int peak = 0;
		for (int hp : past) peak = Math.max( peak, hp );
		return peak;
	}

	public MageSpell quick(){ return quick; }

	public void setQuick( MageSpell s ){
		if (quick == s){
			quick = null;
			ActionIndicator.clearAction( this );
		} else {
			quick = s;
			ActionIndicator.setAction( this );
		}
		ActionIndicator.refresh();
	}

	// ── 행동 버튼
	@Override
	public String actionName(){ return quick == null ? null : quick.title(); }

	@Override
	public int actionIcon(){ return quick == null ? super.icon() : quick.icon(); }

	@Override
	public Visual secondaryVisual(){
		BitmapText txt = new BitmapText( PixelScene.pixelFont );
		int cost = quick == null ? 0 : quick.cost( (Hero) target );
		boolean wait = quick == MageSpell.BLINK && blinkCd > 0;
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
		if (quick != null) MageCast.use( (Hero) target, quick );
	}

	//길게 누르면 마법 창
	@Override
	public boolean doLongAction(){
		ArcaneTome tome = ArcaneTome.held( (Hero) target );
		if (tome == null) return false;
		GameScene.show( new WndMageSpells( tome, (Hero) target, false ) );
		return true;
	}

	private static final String MANA = "mana", LAST = "last_max", QUICK = "quick", BLINK = "blink_cd";

	@Override
	public void storeInBundle( Bundle bundle ){
		super.storeInBundle( bundle );
		bundle.put( MANA, mana );
		bundle.put( LAST, lastMax );
		bundle.put( BLINK, blinkCd );
		if (quick != null) bundle.put( QUICK, quick );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ){
		super.restoreFromBundle( bundle );
		mana = bundle.getFloat( MANA );
		lastMax = bundle.getInt( LAST );
		blinkCd = bundle.getInt( BLINK );
		quick = bundle.contains( QUICK ) ? bundle.getEnum( QUICK, MageSpell.class ) : null;
	}
}
