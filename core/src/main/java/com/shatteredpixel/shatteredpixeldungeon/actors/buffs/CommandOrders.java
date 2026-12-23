/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 지휘관(테이머 전직)의 지휘: 행동 버튼으로 지휘 창을 열어 나와 있는 동료에게 지시함
 *  - 지휘력: 최대 3, 25턴마다 1 회복 (재빠른 호령 특성으로 빨라짐)
 *  - 필살 공격(2) · 기술 지시(1) · 공격 지시 · 이동 지시 · 방어 지시 · 자유 행동
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.buffs;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroSubClass;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.ActionIndicator;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndCommand;
import com.watabou.noosa.BitmapText;
import com.watabou.noosa.Visual;
import com.watabou.utils.Bundle;

public class CommandOrders extends Buff implements ActionIndicator.Action {

	{
		type = buffType.NEUTRAL;
		revivePersists = true;
	}

	public static final int MAX_POINTS = 3;
	public static final float TURNS_PER_POINT = 25f;
	public static final int COST_SIGNATURE = 2, COST_SKILL = 1;

	public float points = MAX_POINTS;

	public static CommandOrders get( Hero hero ){
		return hero == null ? null : hero.buff( CommandOrders.class );
	}

	public boolean spend( int cost ){
		if (points < cost) return false;
		points -= cost;
		ActionIndicator.refresh();
		return true;
	}

	public void regain( float n ){
		points = Math.min( MAX_POINTS, points + n );
		ActionIndicator.refresh();
	}

	@Override
	public boolean act(){
		if (points < MAX_POINTS && target instanceof Hero){
			points = Math.min( MAX_POINTS, points + (1f + 0.25f * ((Hero) target).pointsInTalent( Talent.QUICK_COMMAND )) / TURNS_PER_POINT );
		}
		refreshButton();
		spend( TICK );
		return true;
	}

	@Override
	public int icon(){
		return BuffIndicator.NONE;
	}

	@Override
	public void fx( boolean on ){
		if (on) refreshButton();
	}

	@Override
	public void detach(){
		super.detach();
		ActionIndicator.clearAction( this );
	}

	private boolean wantsButton(){
		return target instanceof Hero && target == Dungeon.hero && target.isAlive()
				&& ((Hero) target).subClass == HeroSubClass.COMMANDER;
	}

	public void refreshButton(){
		if (wantsButton()){
			if (ActionIndicator.action != this) ActionIndicator.setAction( this );
			else ActionIndicator.refresh();
		} else if (ActionIndicator.action == this){
			ActionIndicator.clearAction( this );
		}
	}

	@Override
	public String actionName(){
		return Messages.get( this, "action_name" );
	}

	@Override
	public int actionIcon(){
		return HeroIcon.COMMANDER;
	}

	@Override
	public Visual secondaryVisual(){
		BitmapText txt = new BitmapText( PixelScene.pixelFont );
		txt.text( Integer.toString( (int) points ) );
		txt.hardlight( (int) points >= COST_SIGNATURE ? CharSprite.POSITIVE : CharSprite.NEUTRAL );
		txt.measure();
		return txt;
	}

	@Override
	public int indicatorColor(){
		return com.shatteredpixel.shatteredpixeldungeon.AnotherMode.isSummoner( Dungeon.hero ) ? 0x4A44A0 : 0x8A4A2A;
	}

	@Override
	public void doAction(){
		GameScene.show( new WndCommand( this ) );
	}

	@Override
	public void storeInBundle( Bundle bundle ){
		super.storeInBundle( bundle );
		bundle.put( "points", points );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ){
		super.restoreFromBundle( bundle );
		points = bundle.getFloat( "points" );
	}
}
